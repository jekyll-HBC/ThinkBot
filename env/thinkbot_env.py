"""
Custom ManiSkill3 environment: red_cube + blue_plate on a table.
Registers as "ThinkBot-v1".
"""
from typing import Any, Union

import numpy as np
import sapien
import torch

import mani_skill.envs.utils.randomization as randomization
from mani_skill.agents.robots import Panda
from mani_skill.envs.sapien_env import BaseEnv
from mani_skill.sensors.camera import CameraConfig
from mani_skill.utils import sapien_utils
from mani_skill.utils.building import actors
from mani_skill.utils.registration import register_env
from mani_skill.utils.scene_builder.table import TableSceneBuilder
from mani_skill.utils.structs.pose import Pose


@register_env("ThinkBot-v1", max_episode_steps=1000)
class ThinkBotEnv(BaseEnv):
    """
    Scene: Panda arm, table, red_cube and blue_plate.
    Supported primitives: pick, place (cube onto plate), push.
    """

    SUPPORTED_ROBOTS = ["panda"]
    agent: Panda

    CUBE_HALF  = 0.02   # 4 cm cube
    PLATE_HALF = [0.06, 0.06, 0.008]  # flat 12x12x1.6 cm plate

    def __init__(self, *args, robot_uids="panda", robot_init_qpos_noise=0.02, **kwargs):
        self.robot_init_qpos_noise = robot_init_qpos_noise
        super().__init__(*args, robot_uids=robot_uids, **kwargs)

    @property
    def _default_sensor_configs(self):
        pose = sapien_utils.look_at(eye=[0.3, -0.4, 0.5], target=[0.0, 0.0, 0.1])
        return [CameraConfig("base_camera", pose, 128, 128, np.pi / 2, 0.01, 100)]

    @property
    def _default_human_render_camera_configs(self):
        pose = sapien_utils.look_at(eye=[0.5, -0.5, 0.6], target=[0.0, 0.0, 0.1])
        return CameraConfig("render_camera", pose, 512, 512, 1, 0.01, 100)

    def _load_agent(self, options: dict):
        super()._load_agent(options, sapien.Pose(p=[-0.615, 0, 0]))

    def _load_scene(self, options: dict):
        self.table_scene = TableSceneBuilder(
            self, robot_init_qpos_noise=self.robot_init_qpos_noise
        )
        self.table_scene.build()

        self.cube = actors.build_cube(
            self.scene,
            half_size=self.CUBE_HALF,
            color=[1, 0, 0, 1],
            name="red_cube",
            initial_pose=sapien.Pose(p=[0.1, 0.0, self.CUBE_HALF]),
        )

        self.plate = actors.build_box(
            self.scene,
            half_sizes=self.PLATE_HALF,
            color=[0.2, 0.4, 1.0, 1],
            name="blue_plate",
            body_type="dynamic",
            initial_pose=sapien.Pose(p=[-0.1, 0.1, self.PLATE_HALF[2]]),
        )

    def _initialize_episode(self, env_idx: torch.Tensor, options: dict):
        with torch.device(self.device):
            b = len(env_idx)
            self.table_scene.initialize(env_idx)

            # Place red_cube on table, random xy in [-0.08, 0.08]
            cube_xyz = torch.zeros((b, 3))
            cube_xyz[:, :2] = torch.rand((b, 2)) * 0.16 - 0.08
            cube_xyz[:, 0] += 0.1
            cube_xyz[:, 2] = self.CUBE_HALF
            qs = randomization.random_quaternions(b, lock_x=True, lock_y=True)
            self.cube.set_pose(Pose.create_from_pq(cube_xyz, qs))

            # Place blue_plate on table, random xy, away from cube
            plate_xyz = torch.zeros((b, 3))
            plate_xyz[:, :2] = torch.rand((b, 2)) * 0.12 - 0.06
            plate_xyz[:, 0] -= 0.1
            plate_xyz[:, 1] += 0.1
            plate_xyz[:, 2] = self.PLATE_HALF[2]
            self.plate.set_pose(Pose.create_from_pq(plate_xyz))

    def _get_obs_extra(self, info: dict):
        obs = dict(
            is_grasped=info["is_grasped"],
            tcp_pose=self.agent.tcp_pose.raw_pose,
        )
        if "state" in self.obs_mode:
            cube_p  = self.cube.pose.p
            plate_p = self.plate.pose.p
            tcp_p   = self.agent.tcp_pose.p
            obs.update(
                cube_pose=self.cube.pose.raw_pose,
                plate_pose=self.plate.pose.raw_pose,
                tcp_to_cube_pos=cube_p  - tcp_p,
                tcp_to_plate_pos=plate_p - tcp_p,
                cube_to_plate_pos=plate_p - cube_p,
            )
        return obs

    def evaluate(self):
        cube_p  = self.cube.pose.p
        plate_p = self.plate.pose.p
        # Success: cube is within 5 cm of plate center horizontally and resting on it
        xy_dist = torch.linalg.norm(cube_p[:, :2] - plate_p[:, :2], dim=1)
        is_placed = xy_dist < 0.07
        is_grasped = self.agent.is_grasping(self.cube)
        is_static  = self.agent.is_static(0.2)
        return {
            "success": is_placed & is_static,
            "is_placed": is_placed,
            "is_grasped": is_grasped,
            "is_robot_static": is_static,
        }

    def compute_dense_reward(self, obs: Any, action: torch.Tensor, info: dict):
        tcp_p   = self.agent.tcp_pose.p
        cube_p  = self.cube.pose.p
        plate_p = self.plate.pose.p

        reach = 1 - torch.tanh(5 * torch.linalg.norm(cube_p - tcp_p, dim=1))
        reward = reach

        is_grasped = info["is_grasped"]
        reward += is_grasped.float()

        place = 1 - torch.tanh(5 * torch.linalg.norm(plate_p - cube_p, dim=1))
        reward += place * is_grasped.float()

        reward[info["success"]] = 5
        return reward

    def compute_normalized_dense_reward(self, obs: Any, action: torch.Tensor, info: dict):
        return self.compute_dense_reward(obs=obs, action=action, info=info) / 5
