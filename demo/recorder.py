import matplotlib.pyplot as plt
import imageio


def plot_metrics(metrics: dict, output_path: str = "metrics.png"):
    by_diff = metrics.get("by_difficulty", {})
    if by_diff:
        labels = list(by_diff.keys())
        rates = [
            by_diff[k]["successes"] / by_diff[k]["total"] if by_diff[k]["total"] else 0
            for k in labels
        ]
    else:
        labels = ["overall"]
        rates = [metrics.get("success_rate", 0)]
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(labels, rates)
    ax.set_ylim(0, 1)
    ax.set_ylabel("Success Rate")
    ax.set_title(f"ThinkBot Evaluation  (n={metrics.get('total', 0)})")
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close(fig)


def save_episode_video(frames: list, output_path: str = "episode.mp4", fps: int = 10):
    imageio.mimwrite(output_path, frames, fps=fps, codec="libx264")
