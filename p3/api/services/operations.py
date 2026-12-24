
from typing import Literal
import pathlib
from pydantic import BaseModel, Field, ConfigDict

OP = Literal["create", "modify", "delete"]

def do_create(file_path: str, content: str):
    if not file_path:
        raise ValueError("File path must be provided for create operation.")
    if not content:
        raise ValueError("Content must be provided for create operation.")

    try:
        file = pathlib.Path(file_path).parent.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        raise FileExistsError("File already exists.")

    with open(file_path, "w") as f:
        f.write(content)
    pass

def do_modify(file_path: str, content: str):
    if not file_path:
        raise ValueError("File path must be provided for modify operation.")
    if not content:
        raise ValueError("Content must be provided for modify operation.")
    pass

def do_delete(file_path: str, content: None):
    if not file_path:
        raise ValueError("File path must be provided for delete operation.")
    pass


OPERATIONS = {
    "create": do_create,
    "modify": do_modify,
    "delete": do_delete,
}

OP = Literal["create", "modify", "delete"]

def command(op: OP, file_path: str, content: str):
    if op not in OPERATIONS:
        raise ValueError(f"Invalid operation: {op}")
    return OPERATIONS[op](file_path, content)

