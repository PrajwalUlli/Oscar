import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def write_progress(
    progress_file: Path, filename: str, percent: int, status="downloading"
):
    """Atomic JSON write so the API never reads partial JSON."""
    data = {
        "meta": {"filename": filename},
        "data": {"progress": percent, "status": status},
    }

    tmp_file = progress_file.with_suffix(".tmp")

    with tmp_file.open("w") as f:
        json.dump(data, f)

    tmp_file.replace(progress_file)


def cleanup_temp_files(output_dir: Path, video_name: str):
    """Remove leftover yt-dlp fragment/temp files."""
    for trash in output_dir.glob(f"{video_name}*"):
        if any(x in trash.name for x in ["-Frag", ".part", ".ytdl"]):
            try:
                trash.unlink()
            except Exception:
                pass


def run_yt_dlp(args, progress_file, output_file, last_percent):
    """Runs yt-dlp once and returns updated progress."""
    process = subprocess.Popen(
        args,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )

    for line in process.stdout:
        line = line.strip()

        if "%" not in line:
            continue

        try:
            percent_str = line.replace("%", "").strip()

            if percent_str == "N/A":
                continue

            percent = int(float(percent_str))

            if percent > last_percent:
                last_percent = percent
                write_progress(progress_file, output_file.name, percent)

        except Exception:
            pass

    process.wait()

    return process.returncode, last_percent


def move_final_file(output_file: Path, video_name: str, type: str):
    """Move completed file based on type."""

    if type == "movie":
        movies_dir = Path("./data/movies").resolve()
        movies_dir.mkdir(parents=True, exist_ok=True)

        destination = movies_dir / output_file.name

    elif type == "tv":
        parts = video_name.split("--")

        show_name = parts[0]
        episode_name = parts[-1]

        tv_dir = Path("./data/tvs").resolve()
        show_dir = tv_dir / show_name

        show_dir.mkdir(parents=True, exist_ok=True)

        destination = show_dir / f"{episode_name}.mp4"

    else:
        raise ValueError(f"Unknown download type: {type}")

    shutil.move(str(output_file), str(destination))

    return destination


def download_hls_video_fast(
    m3u8_url: str,
    referer: str,
    video_name: str,
    progress_name: str,
    type: str,
    user_agent: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
) -> None:
    output_file = Path(f"./downloads/{video_name}.mp4").resolve()
    output_dir = output_file.parent
    output_dir.mkdir(parents=True, exist_ok=True)

    progress_file = Path(tempfile.gettempdir()) / f"{progress_name}.json"

    cleanup_temp_files(output_dir, video_name)

    write_progress(progress_file, output_file.name, 0, "initializing")

    args = [
        sys.executable,
        "-m",
        "yt_dlp",
        m3u8_url,
        "--add-header",
        f"Referer:{referer}",
        "--user-agent",
        user_agent,
        "-o",
        str(output_file),
        "--continue",
        "--part",
        # Stability
        "--concurrent-fragments",
        "32",
        "--fragment-retries",
        "infinite",
        "--retry-sleep",
        "2",
        "--sleep-requests",
        "0.5",
        "--file-access-retries",
        "100",
        "--hls-prefer-native",
        "--no-keep-fragments",
        # Container handling
        "--remux-video",
        "mp4",
        # Fix timestamps
        "--postprocessor-args",
        "ffmpeg:-fflags +genpts",
        # Progress
        "--progress",
        "--newline",
        "--progress-template",
        "%(progress._percent_str)s",
        "--quiet",
        "--no-warnings",
        "-f",
        "bestvideo+bestaudio/best",
        "--http-chunk-size",
        "10M",
    ]

    last_percent = 0
    attempt = 0

    while True:
        attempt += 1

        write_progress(
            progress_file,
            output_file.name,
            last_percent,
            f"retrying_attempt_{attempt}",
        )

        try:
            returncode, last_percent = run_yt_dlp(
                args,
                progress_file,
                output_file,
                last_percent,
            )

            # Stop retrying if file already downloaded
            if output_file.exists() and output_file.stat().st_size > 0:
                write_progress(progress_file, output_file.name, 100, "completed")

                final_path = move_final_file(output_file, video_name, type)

                print(f"Moved completed file to: {final_path}")

                break

            print(f"Download incomplete. Retrying attempt {attempt}")

        except Exception as e:
            print(f"Download crashed. Retrying attempt {attempt}: {e}")

        time.sleep(3)

    cleanup_temp_files(output_dir, video_name)
