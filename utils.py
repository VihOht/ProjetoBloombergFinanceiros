import os
from pathlib import Path
import re
import json

ROOT_DIR = Path(os.path.dirname(__file__))
PROMPT_DIR = ROOT_DIR / "prompts"
PROMPT_TEMPLATE_NAME = "p_{}.txt"
JSON_DIR = ROOT_DIR / "json"
JSON_TEMPLATE_NAME = "data_{}.json"


def prompt(name: str) -> list[str]:
    os.makedirs(PROMPT_DIR, exist_ok=True)
    prompt_dir_path = Path(PROMPT_DIR)
    all_files = prompt_dir_path.rglob("p_*.txt")
    if not all_files:
        raise FileNotFoundError("No prompt files found.")
    for file in all_files:
        if file.name == PROMPT_TEMPLATE_NAME.format(name):
            prompt_path = file
            break
    else:
        raise FileNotFoundError(f"Prompt file '{PROMPT_TEMPLATE_NAME.format(name)}' not found.")
    with open(prompt_path, "r", encoding="utf-8") as f:
        content = f.read()
    return content.encode().decode("unicode_escape").splitlines()


def print_prompt(n: int = 0) -> None:
    prompt_lines = prompt(n)
    print(Colors.colorize("\n".join(prompt_lines)))
    return len(prompt_lines)

    

def clear_screen(n: int) -> None:
    for _ in range(n):
        print("\033[F\033[K", end="")
        
def ask_question(n: int = 0) -> str:
    n_lines = print_prompt(n)
    answer = input(Colors.colorize("{b-white}: "))
    clear_screen(n_lines + 1)
    return answer

def print_colored(text: str, modifiers: list[str]) -> None:
    for modifier in modifiers:
        text = f"{{{modifier}}}" + text
    text += "{reset}"
    colored_text = Colors.colorize(text)
    print(colored_text)
    
def clear_all() -> None:
    n = 0
    while True:
        n += int(input(Colors.colorize("{b-white}Enter the number of lines to clear: ")))
        clear_screen(n + 1)
        if (input(Colors.colorize("{b-white}Do you want to clear more lines? (y/n): ")).lower() != "y"):
            break
        n = 1
    
    
class Colors:
    COLORS = {
        "red": "31",
        "green": "32",
        "yellow": "33",
        "blue": "34",
        "magenta": "35",
        "cyan": "36",
        "white": "37",
    }
    BRIGHT_COLORS = {
        "b-red": "91",
        "b-green": "92",
        "b-yellow": "93",
        "b-blue": "94",
        "b-magenta": "95",
        "b-cyan": "96",
        "b-white": "97",
    }
    BACKGROUND_COLORS = {
        "bg-red": "41",
        "bg-green": "42",
        "bg-yellow": "43",
        "bg-blue": "44",
        "bg-magenta": "45",
        "bg-cyan": "46",
        "bg-white": "47",
    }
    STYLE = {
        "reset": "0",
        "bold": "1",
        "dim": "2",
        "italic": "3",
        "underline": "4",
        "blink": "5",
        "reverse": "7",
        "hidden": "8",
    }
    CURSOR_MOVE = {
        "up": "A",
        "down": "B",
        "forward": "C",
        "backward": "D",
        "home": "H",
    }
    RGB = {
        "rgb": "38;2;{r};{g};{b}",
        "bg-rgb": "48;2;{r};{g};{b}",
    }
    CLEAR = {
        "line": "2K",
        "screen": "2J",
    }
    dict = {
        **COLORS,
        **BRIGHT_COLORS,
        **BACKGROUND_COLORS,
        **STYLE,
        **CURSOR_MOVE,
        **RGB,
        **CLEAR,
    }
    
    
    @staticmethod
    def translate(color: str) -> str:
        color = color.lower()
        color_code = "["
        if color in Colors.dict:
            color_code += Colors.dict[color]
        elif "rgb" in color:
            match = re.match(r"(bg-)?rgb\((\d{1,3}),\s*(\d{1,3}),\s*(\d{1,3})\)", color)
            if match:
                prefix = "bg-" if match.group(1) else ""
                r, g, b = match.group(2), match.group(3), match.group(4)
                color_code += Colors.RGB[prefix + "rgb"].format(r=r, g=g, b=b)
            else:
                color_code += "0"
        else:
            color_code += "0"
        color_code += "m"
        return color_code

    @staticmethod
    def colorize(text: str) -> str:
        pattern = r"\{(.*?)\}"
        matches = re.findall(pattern, text)
        for match in matches:
            color_code = Colors.translate(match)
            text = text.replace(f"{{{match}}}", f"\033{color_code}")
        return f"{text}\033[0m"


    
def write_json(name: str, data: dict) -> None:
    file_path = JSON_DIR / JSON_TEMPLATE_NAME.format(name)
    os.makedirs(JSON_DIR, exist_ok=True)
    os.makedirs(Path(file_path).parent, exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)
        
def read_json(name: str) -> dict:
    file_path = JSON_DIR / JSON_TEMPLATE_NAME.format(name)
    os.makedirs(JSON_DIR, exist_ok=True)
    os.makedirs(Path(file_path).parent, exist_ok=True)
    if not file_path.exists():
        write_json(name, {})
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)
        
def append_json(name: str, data: dict) -> None:
    existing_data = read_json(name)
    existing_data.update(data)
    write_json(name, existing_data)
    