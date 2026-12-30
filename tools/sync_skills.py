"""Package the reviewed Git revision of AERAG Skills. No fetching or hook execution."""
from argparse import ArgumentParser
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ("aerag", "aerag-setup", "agentboard", "orchestrator")
FILES = [f"skills/{name}/{file}" for name in SKILLS for file in ("SKILL.md", "agents/openai.yaml")]
FILES.append("skills/orchestrator/references/auftrag.md")


def snapshot(source):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(source), *args])

    revision = git("rev-parse", "--verify", "HEAD^{commit}").decode().strip()
    if git("status", "--porcelain", "--", "skills", "LICENSE"):
        raise SystemExit("Commit or set aside skill and license changes first.")
    if set(git("ls-tree", "-r", "--name-only", revision, "skills").decode().splitlines()) != set(FILES):
        raise SystemExit("Unexpected source layout. Review the list of packaged files.")
    files = {path: git("show", revision + ":" + path) for path in FILES}
    license_text = git("show", revision + ":LICENSE")
    if b"Apache License" not in license_text or b"Version 2.0" not in license_text:
        raise SystemExit("Review license before packaging.")
    data = {"source": "https://github.com/Aerag-AI/aerag-skills", "revision": revision, "sha256": {}}
    outputs = {"LICENSE-APACHE": license_text, "plugins/aerag/LICENSE": license_text}
    for path, body in sorted(files.items()):
        name = path.split("/")[1]
        if path.endswith("SKILL.md") and not body.startswith(f"---\nname: {name}\n".encode()):
            raise SystemExit(f"Unexpected skill identity in {path}")
        data["sha256"][path] = hashlib.sha256(body).hexdigest()
        if path.endswith(".yaml"):
            body = body.replace(f"${name}".encode(), f"$aerag:{name}".encode())
        else:
            outputs[path] = body
        outputs["plugins/aerag/" + path] = body
    outputs["skills.lock.json"] = (json.dumps(data, indent=2) + "\n").encode()
    return outputs


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    outputs = snapshot(args.source.resolve())
    for path, body in outputs.items():
        dest = ROOT / path
        if not dest.resolve().is_relative_to(ROOT) or dest.is_symlink():
            raise SystemExit(f"Unsafe destination {path}")
        if args.check:
            if not dest.is_file() or dest.read_bytes().replace(b"\r\n", b"\n") != body:
                raise SystemExit(f"Out of sync: {path}")
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(body)
    print(f"Checked {len(outputs)} files" if args.check else f"Packaged {len(outputs)} files")


if __name__ == "__main__":
    main()
