#!/usr/bin/env python3
import argparse
import ftplib
import getpass
import json
import os
from pathlib import Path, PurePosixPath

SFTP_CONFIG_PATH = ".vscode/sftp.json"


APP_FILES = (
    "favicon.svg",
    "icon-192.png",
    "icon-512.png",
    "manifest.webmanifest",
    "sudoku.css",
    "sudoku.js",
    "index.html",
    "service-worker.js",
)


def publication_files(root=Path(".")):
    files = [root / name for name in APP_FILES]
    missing = [path.name for path in files if not path.is_file()]
    if missing:
        raise FileNotFoundError("Appfiler saknas: " + ", ".join(missing))
    return files


def load_env(env_path=None):
    env_path = env_path or os.environ.get("PUBLISH_ENV_FILE", ".env")
    env_vars = {}
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as env_file:
            for line in env_file:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                env_vars[key.strip()] = value.strip()
    return env_vars


def ensure_remote_directory(ftp, remote_path):
    current_path = PurePosixPath("/")
    for part in PurePosixPath(str(remote_path)).parts:
        if part == "/":
            continue
        current_path /= part
        try:
            ftp.mkd(str(current_path))
            print(f"Skapade mapp: {current_path}")
        except ftplib.error_perm as error:
            if not str(error).startswith("550"):
                raise


def main():
    parser = argparse.ArgumentParser(description="Publish the Sudoku app using the established FTP configuration.")
    parser.add_argument("--dry-run", action="store_true", help="List app files without reading credentials or connecting.")
    args = parser.parse_args()
    try:
        app_files = publication_files()
    except FileNotFoundError as error:
        print(f"FEL: {error}")
        return 1
    if args.dry_run:
        print("\n".join(str(path) for path in app_files))
        return 0

    print("--- Python FTP Publisher ---")

    try:
        with open(SFTP_CONFIG_PATH, "r", encoding="utf-8") as config_file:
            lines = [
                line for line in config_file
                if not line.strip().startswith("//")
            ]
            config = json.loads("".join(lines))
    except FileNotFoundError:
        print(f"FEL: Konfigurationsfilen '{SFTP_CONFIG_PATH}' saknas.")
        return 1
    except json.JSONDecodeError as error:
        print(f"FEL: Ogiltig JSON i '{SFTP_CONFIG_PATH}': {error}")
        return 1

    host = config.get("host")
    username = config.get("username")
    remote_base_path = PurePosixPath(config.get("remotePath", "/"))

    if not host or not username:
        print("FEL: 'host' och 'username' måste anges i sftp.json.")
        return 1

    env = load_env()
    password = env.get("FTP-PASSWORD") or env.get("FTP_PASSWORD")
    if password:
        print("Använder lösenord från miljöfil.")
    else:
        password = getpass.getpass(f"Ange lösenord för {username}@{host}: ")

    try:
        with ftplib.FTP(host, username, password, timeout=30) as ftp:
            ftp.set_pasv(True)
            print(f"Ansluten till {host}.")
            print(f"Fjärrsökväg: {remote_base_path}")
            ensure_remote_directory(ftp, remote_base_path)

            # Explicit app assets first, HTML next, offline cache activation last.
            for local_file in app_files:
                remote_file = remote_base_path / local_file.name
                print(f"Laddar upp: {local_file.name} -> {remote_file}")
                with local_file.open("rb") as file_handle:
                    ftp.storbinary(f"STOR {remote_file}", file_handle)

        print("Publicering klar!")
        return 0
    except ftplib.all_errors as error:
        print(f"FTP-FEL: {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
