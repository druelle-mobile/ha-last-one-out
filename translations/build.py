"""Write the translated blueprints from the English one.

A Home Assistant blueprint holds a single language, so each language needs its own
file. They are generated: only the English blueprint and translations/*.yaml are
edited by hand.

    python translations/build.py            write them
    python translations/build.py --check    fail if they are not up to date
"""

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "blueprints" / "automation" / "last_one_out"
SOURCE = FOLDER / "last_one_out.yaml"
HEADER = "# Generated from last_one_out.yaml and translations/{language}.yaml: do not edit.\n"
VERSION_MARK = " # x-release-please-version"
TEXT_KEYS = ("name", "description", "label", "unit_of_measurement")


class Input(str):
    """The name that follows an `!input` tag."""


class Loader(yaml.SafeLoader):
    pass


class Dumper(yaml.SafeDumper):
    def increase_indent(self, flow=False, indentless=False):
        return super().increase_indent(flow, False)

    def ignore_aliases(self, data):
        return True


def write_text(dumper, text):
    style = None
    if "\n" in text:
        style = "|"
    elif len(text) > 70:
        style = ">"
    return dumper.represent_scalar("tag:yaml.org,2002:str", text, style=style)


Loader.add_constructor("!input", lambda loader, node: Input(node.value))
Dumper.add_representer(str, write_text)
Dumper.add_representer(Input, lambda d, name: d.represent_scalar("!input", str(name)))


def translate_texts(node, texts, used):
    """Translate the names, descriptions and labels of the blueprint's inputs."""
    if isinstance(node, list):
        return [translate_texts(item, texts, used) for item in node]
    if not isinstance(node, dict):
        return node
    result = {}
    for key, value in node.items():
        if key in TEXT_KEYS and isinstance(value, str):
            used.add(value)
            result[key] = texts.get(value, value)
        elif key == "default":
            result[key] = value
        else:
            result[key] = translate_texts(value, texts, used)
    return result


def translate_messages(node, messages, used):
    """Translate the parts of templates and texts found in `messages`."""
    if isinstance(node, dict):
        return {k: translate_messages(v, messages, used) for k, v in node.items()}
    if isinstance(node, list):
        return [translate_messages(item, messages, used) for item in node]
    if isinstance(node, str) and not isinstance(node, Input):
        for message, translation in messages.items():
            if message in node:
                used.add(message)
                node = node.replace(message, translation)
    return node


def build(language: str) -> str:
    source = yaml.load(SOURCE.read_text(encoding="utf-8"), Loader)
    strings = yaml.safe_load(
        (ROOT / "translations" / f"{language}.yaml").read_text(encoding="utf-8")
    )
    texts, messages = strings["texts"], strings["messages"]

    used_texts, used_messages = set(), set()
    result = {
        key: translate_texts(value, texts, used_texts)
        if key == "blueprint"
        else translate_messages(value, messages, used_messages)
        for key, value in source.items()
    }
    problems = [f"not translated: {text!r}" for text in used_texts - texts.keys()]
    problems += [
        f"not in the blueprint any more: {text!r}"
        for text in (texts.keys() - used_texts) | (messages.keys() - used_messages)
    ]
    if problems:
        sys.exit("\n".join(f"{language}.yaml, {problem}" for problem in problems))

    # Home Assistant imports the blueprint again from this address: keep the language.
    target = f"last_one_out_{language}.yaml"
    result["blueprint"]["source_url"] = source["blueprint"]["source_url"].replace(
        SOURCE.name, target
    )

    output = HEADER.format(language=language)
    for line in yaml.dump(
        result, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=88
    ).splitlines():
        if line.startswith("  blueprint_version: "):
            line = f'  blueprint_version: "{source["variables"]["blueprint_version"]}"'
            line += VERSION_MARK
        output += line + "\n"
    if yaml.load(output, Loader) != result:
        sys.exit(f"{language}: the generated file does not say the same thing")
    return output


def main() -> int:
    outdated = False
    for file in sorted((ROOT / "translations").glob("*.yaml")):
        target = FOLDER / f"last_one_out_{file.stem}.yaml"
        content = build(file.stem)
        if target.exists() and target.read_text(encoding="utf-8") == content:
            continue
        if "--check" in sys.argv:
            print(f"{target.name} is out of date: run python translations/build.py")
            outdated = True
        else:
            target.write_text(content, encoding="utf-8", newline="\n")
            print(f"{target.name} written")
    return int(outdated)


if __name__ == "__main__":
    sys.exit(main())
