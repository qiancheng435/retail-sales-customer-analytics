import hashlib, time, urllib.request
from pathlib import Path

revision = "5b5d06192b9856edd04e4d405787af2f2e4a1fef"


def fetch():
    for line in Path("data/SHA256SUMS").read_text().splitlines():
        digest, name = line.split()
        file = Path("data/raw") / name
        file.parent.mkdir(exist_ok=True)
        if file.exists() and hashlib.sha256(file.read_bytes()).hexdigest() == digest:
            continue
        for attempt in range(4):
            try:
                print("Downloading", name)
                with urllib.request.urlopen(
                    f"https://raw.githubusercontent.com/bradleyboehmke/completejourney/{revision}/data/{name}",
                    timeout=120,
                ) as response:
                    b = response.read()
                if not b or hashlib.sha256(b).hexdigest() != digest:
                    raise ValueError(name + " checksum mismatch")
                file.write_bytes(b)
                break
            except (OSError, ValueError):
                if attempt == 3:
                    raise
                time.sleep(2**attempt)


if __name__ == "__main__":
    fetch()
