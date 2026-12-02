#!/usr/bin/env python3
import argparse
import io
import os
import sys
import time
import zipfile
import requests

API = "https://api.github.com"

def headers(token: str) -> dict:
    return {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }

def trigger(repo: str, wf: str, ref: str, build_type: str, node_ver: str, token: str) -> None:
    url = f"{API}/repos/{repo}/actions/workflows/{wf}/dispatches"
    payload = {
        "ref": ref, 
        "inputs": {"build_type": build_type, "node_version": node_ver}
    }
    r = requests.post(url, headers=headers(token), json=payload, timeout=30)
    if r.status_code == 204:
        print("[+] Workflow React Native berhasil dipicu")
    else:
        sys.exit(f"[!] Gagal trigger: {r.status_code} {r.text}")

def find_run(repo: str, wf: str, token: str) -> int:
    url = f"{API}/repos/{repo}/actions/workflows/{wf}/runs?per_page=1"
    for _ in range(60):
        time.sleep(3)
        runs = requests.get(url, headers=headers(token), timeout=30).json()
        if runs.get("workflow_runs"):
            return runs["workflow_runs"][0]["id"]
    sys.exit("[!] Run tidak ditemukan")

def wait_run(repo: str, run_id: int, token: str) -> None:
    url = f"{API}/repos/{repo}/actions/runs/{run_id}"
    while True:
        st = requests.get(url, headers=headers(token), timeout=30).json()
        print(f"    status={st['status']} conclusion={st['conclusion']}")
        if st["status"] == "completed":
            if st["conclusion"] != "success":
                sys.exit(f"[!] Build gagal: {st['conclusion']}")
            return
        time.sleep(10)

def download_artifacts(repo: str, run_id: int, token: str, out_dir: str) -> None:
    url = f"{API}/repos/{repo}/actions/runs/{run_id}/artifacts"
    arts = requests.get(url, headers=headers(token), timeout=30).json().get("artifacts", [])
    if not arts:
        sys.exit("[!] Tidak ada artifact (APK).")
    os.makedirs(out_dir, exist_ok=True)
    for a in arts:
        name = a["name"]
        print(f"[+] Download {name}")
        r = requests.get(a["archive_download_url"], headers=headers(token), allow_redirects=True, timeout=120)
        r.raise_for_status()
        with zipfile.ZipFile(io.BytesIO(r.content)) as zf:
            zf.extractall(os.path.join(out_dir, name))
    print(f"[✓] Selesai -> {out_dir}")

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True, help="user/repo (repo tooling)")
    ap.add_argument("--workflow", default="build-rn.yml")
    ap.add_argument("--ref", default="main")
    ap.add_argument("--type", default="release", help="release atau debug")
    ap.add_argument("--node", default="20", help="Versi Node.js")
    ap.add_argument("--out", default="rn_out")
    ap.add_argument("--skip-trigger", action="store_true")
    args = ap.parse_args()

    token = os.environ.get("GH_TOKEN")
    if not token:
        sys.exit("[!] env GH_TOKEN belum di-set")

    if args.skip_trigger:
        url = f"{API}/repos/{args.repo}/actions/workflows/{args.workflow}/runs?status=success&per_page=1"
        runs = requests.get(url, headers=headers(token), timeout=30).json().get("workflow_runs", [])
        if not runs: sys.exit("[!] Belum ada build yang sukses.")
        run_id = runs[0]["id"]
    else:
        trigger(args.repo, args.workflow, args.ref, args.type, args.node, token)
        run_id = find_run(args.repo, args.workflow, token)
        print(f"[+] Run ID: {run_id}")
        wait_run(args.repo, run_id, token)

    download_artifacts(args.repo, run_id, token, args.out)

if __name__ == "__main__":
    main()
