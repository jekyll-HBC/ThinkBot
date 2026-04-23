import numpy as np
from unittest.mock import patch

METRICS = {
    "total": 3,
    "successes": 2,
    "success_rate": 0.667,
    "avg_retries": 0.5,
    "avg_steps": 1.5,
    "elapsed_s": 10.0,
    "by_difficulty": {"simple": {"total": 1, "successes": 1}},
    "raw": [{"success": True, "retries": 0, "steps_executed": 1,
             "instruction": "pick cube", "difficulty": "simple"}],
}


@patch("demo.recorder.plt")
def test_plot_metrics_calls_savefig(mock_plt, tmp_path):
    from demo.recorder import plot_metrics
    from unittest.mock import MagicMock
    mock_fig = MagicMock()
    mock_ax = MagicMock()
    mock_plt.subplots.return_value = (mock_fig, mock_ax)
    out = str(tmp_path / "chart.png")
    plot_metrics(METRICS, output_path=out)
    mock_plt.savefig.assert_called_once_with(out)


@patch("demo.recorder.imageio")
def test_save_video_calls_mimwrite(mock_imageio, tmp_path):
    from demo.recorder import save_episode_video
    frames = [np.zeros((64, 64, 3), dtype=np.uint8) for _ in range(5)]
    save_episode_video(frames, str(tmp_path / "ep.mp4"))
    mock_imageio.mimwrite.assert_called_once()
