"""Build a wheel and run the numerical suite outside the source checkout."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def call(command, **kwargs):
    return subprocess.run(command, check=True, timeout=300, **kwargs)


def main():
    root = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory(prefix="isgt-installed-") as directory:
        temporary = Path(directory)
        build = temporary / "build"
        shutil.copytree(root / "src", build / "src", ignore=shutil.ignore_patterns("__pycache__", "*.egg-info"))
        for name in ("pyproject.toml", "README.md", "LICENSE"):
            shutil.copyfile(root / name, build / name)
        wheels = temporary / "wheels"
        call([sys.executable,"-m","pip","wheel","--no-deps","--no-build-isolation",str(build),"-w",str(wheels)])
        wheel, = wheels.glob("*.whl")
        environment = temporary / "environment"
        call([sys.executable,"-m","venv",str(environment)])
        python = environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        call([str(python),"-m","pip","install","--no-deps",str(wheel)])
        work = temporary / "check"
        shutil.copytree(root / "tests", work / "tests", ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(root / "examples", work / "examples", ignore=shutil.ignore_patterns("__pycache__"))
        for name in ("portfolio-project.json", "README.md"):
            shutil.copyfile(root/name,work/name)
        env = dict(os.environ)
        env.pop("PYTHONPATH",None)
        imported = call([str(python),"-I","-c","import intrinsic_surface_geodesics as p; print(p.__file__)"],cwd=work,env=env,capture_output=True,text=True)
        if not Path(imported.stdout.strip()).resolve().is_relative_to(environment.resolve()):
            raise AssertionError("Require an isolated installed-wheel import")
        call([str(python),"-I","-m","unittest","discover","-s","tests","-v"],cwd=work,env=env)
    print("PASS: installed wheel, numerical references, mesh refusals, refinement and JSON CLI")


if __name__ == "__main__":
    main()
