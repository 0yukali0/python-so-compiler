import click

from .services.build_pipeline import BuildTask, create_task, run_pipeline


@click.group()
def cli():
    """PySOBuilder — Compile Python projects to .so and package as Docker images."""


@cli.command()
@click.option(
    "--source", required=True, help="Git HTTPS URL or local path to the Python project."
)
@click.option("--ref", default=None, help="Git branch, tag, or commit SHA (optional).")
@click.option("--image-name", required=True, help="Name for the output Docker image.")
@click.option(
    "--tag",
    default="latest",
    show_default=True,
    help="Tag for the output Docker image.",
)
@click.option(
    "--subdir",
    default=None,
    help="Subdirectory within the source to use as the Python project root (optional).",
)
def build(source: str, ref: str | None, image_name: str, tag: str, subdir: str | None):
    """Compile a Python project and package it as a Docker image."""
    task: BuildTask = create_task()

    click.echo(f"Starting build: {image_name}:{tag}")
    click.echo(f"Source: {source}" + (f" @ {ref}" if ref else ""))
    click.echo("")

    try:
        for line in run_pipeline(task, source, ref, image_name, tag, subdir):
            click.echo(line)
    except KeyboardInterrupt:
        click.echo("\n[abort] Build interrupted by user.")
        raise SystemExit(1)

    if task.status == "success":
        click.echo("")
        click.secho(f"✓ Build complete: {image_name}:{tag}", fg="green", bold=True)
    else:
        click.echo("")
        click.secho(f"✗ Build failed: {task.error}", fg="red", bold=True)
        raise SystemExit(1)
