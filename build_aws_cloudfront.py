"""Split a verified Cloudflare Pages build into an AWS entry page and asset bundle."""
import argparse
import os
from pathlib import Path
import shutil


def split_build(source, aws_output, cloudflare_output):
    source = Path(source).resolve()
    aws_output = Path(aws_output).resolve()
    cloudflare_output = Path(cloudflare_output).resolve()
    page = source / 'index.html'

    if not source.is_dir() or not page.is_file():
        raise ValueError(f'Source must be a Pages build containing index.html: {source}')
    if aws_output == cloudflare_output or aws_output in cloudflare_output.parents or cloudflare_output in aws_output.parents:
        raise ValueError('AWS and Cloudflare output directories must be separate')
    for output in (aws_output, cloudflare_output):
        if output == source or output in source.parents or source in output.parents:
            raise ValueError(f'Output must be outside the source directory: {output}')
        if output.exists():
            raise ValueError(f'Choose a fresh output directory: {output}')

    aws_output.mkdir(parents=True)
    shutil.copy2(page, aws_output / 'index.html')
    cloudflare_output.mkdir(parents=True)
    for item in source.rglob('*'):
        relative = item.relative_to(source)
        if relative == Path('index.html'):
            continue
        destination = cloudflare_output / relative
        if item.is_dir():
            destination.mkdir(parents=True, exist_ok=True)
        elif item.is_file():
            destination.parent.mkdir(parents=True, exist_ok=True)
            try:
                os.link(item, destination)
            except OSError:
                shutil.copy2(item, destination)

    print(f'AWS entry page: {aws_output / "index.html"}', flush=True)
    print(f'Cloudflare assets: {cloudflare_output}', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=Path('pages-output'))
    parser.add_argument('--aws-output', type=Path, default=Path('aws-output'))
    parser.add_argument('--cloudflare-output', type=Path, default=Path('cloudflare-assets-output'))
    args = parser.parse_args()
    split_build(args.source, args.aws_output, args.cloudflare_output)
