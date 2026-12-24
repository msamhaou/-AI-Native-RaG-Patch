import typing

import pyyml
import pathlib
import subprocess
import logging
import os

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

def load_config(file_path):
	with open(file_path, 'r') as file:
		config = pyyml.safe_load(file)
	return config

def validation(files:list[pathlib.Path]):
	config = load_config('target/ioc.config.yml').get('validation', {}).get('compile', [])
	if not config:
		raise ValueError("No compile commands found in the configuration.")

	for command in config.values():
		i = command.index("{files}")
		if i == -1:
			raise ValueError(f"Command '{command}' does not contain the placeholder '{{files}}'.")
		command[i:i+1] = [str(f) for f in files]

		result = subprocess.run(command, check=True)
		if result.returncode != 0:
			raise RuntimeError(f"Command '{command}' Error Code {result.returncode},Error details: {result.stderr}.")


def check_file_size(path: str, content:str):
	size = os.path.getsize(path)
	percentage = size * 100/60;
	if (len(content) < percentage):
		raise RuntimeError("OP Error: This Operation Reduce Removed More Then 60% Of The File");
	else:
		logging.info("File Size Check Validated ✅")

def check_touched_files_len(files: list[str]):
	l = len(files)
	if (l > 3):
		raise RuntimeError("OP Error: This Operation Touched More Than 3 Files")
	else:
		logging.info(f"Len Of Touched Files Valid: {l} ✅")
