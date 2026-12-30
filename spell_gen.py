import argparse
import os
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SPELL_DIR = os.path.join(BASE_DIR, "Tool-spell-on-CASIO-fx-580VN_X", "Tool - Spell")


def load_spell_module():
    """Load tool_spell.py definitions without entering its interactive loop."""
    path = os.path.join(SPELL_DIR, "tool_spell.py")
    with open(path, encoding="utf-8") as f:
        src = f.read()
    src = src.replace("hex_key.txt", "takechars.txt")
    head = src.split("while True:")[0]
    cwd = os.getcwd()
    try:
        os.chdir(SPELL_DIR)
        ns = {}
        exec(head, ns)
    finally:
        os.chdir(cwd)
    return ns


def generate_steps(text_spell: str, method: str = "image1"):
    """Generate key sequence steps for text_spell ('image1' or 'tool_spell' flow)."""
    if len(text_spell) > 17:
        raise ValueError(f"Text exceeds 17 chars: {len(text_spell)}")
    ns = load_spell_module()
    chars_hex = ns["chars_hex"]
    hex_key = ns["hex_key"]
    chars_key = ns["chars_key"]

    invalid = [c for c in text_spell if c != " " and c not in chars_hex and c not in chars_key]
    if invalid:
        raise ValueError(f"Unsupported chars: {' '.join(sorted(set(invalid)))}")

    pad = 17 - len(text_spell)
    p1, p2 = divmod(pad, 2)
    padded = (" " * p1) + text_spell + (" " * p1) + (" " * p2)

    hex_list = [chars_hex[c] for c in padded if c in chars_hex]
    get_hex = " ".join(hex_list)
    key_list = [hex_key[ch] for byte_hex in hex_list for ch in byte_hex if ch in hex_key]
    key_count = ns["build_assign_count"](len(key_list))
    get_key = " ".join(key_list)

    assign_text, delete_hex = ns["assign_hex"](get_hex)
    if assign_text.startswith("Error"):
        raise ValueError(assign_text)

    key_assignhex, abc = ns["assign_to_key"](assign_text)
    key_chars = ns["text_to_key_chars"](padded, chars_key)
    spaces = padded.count(" ")
    chars_vn = ns["count_vietnamese_chars"](padded)
    num = (17 - (spaces + chars_vn)) + 14
    key_0 = ns["build_zero_key"](num)

    if method == "image1":
        # Flow verified on physical fx-580VN X (woangfong / Bá khí style)
        s1 = (
            "[SHIFT] [9] [3] ([=])×3 [SHIFT] [MENU SETUP] [1] [3] "
            "[𝒙] [ALPHA] [CALC] [SHIFT] ([𝒙])×2 [SHIFT] [)] [9] [SHIFT] [)] ([9])×3 "
            "[CALC] [=] [AC] [◀] ([DEL])×2 [CALC] [=] [◀] ([SHIFT] [.])×2 "
            "([◀])×2 [DEL] [▼] [SHIFT] [8] [▼] [2] [8] ([◀])×2 [▶] [9] [DEL] [◀] "
            "([DEL])×8 [▶] [ALPHA] [CALC] [𝒙²] [+] [×10ˣ] [1] [=]"
        )
        sec_lines = [ln for ln in assign_text.split("\n") if "=" in ln]
        var_tokens = ["[SHIFT] [7] [4] [8]", "[SHIFT] [7] [4] [9]", "[SHIFT] [7] [1] [4]"]
        n_sec = len(sec_lines)
        interleaved = []
        total_vars_and_hex = 0
        rhs_tokens = []
        for idx_s, ln in enumerate(sec_lines):
            rhs = ln.split("=", 1)[1].strip()
            interleaved.append(var_tokens[idx_s])
            total_vars_and_hex += 1
            for ch in rhs:
                if ch in "ABCDEF":
                    interleaved.append(hex_key[ch])
                    total_vars_and_hex += 1
            if idx_s == 0:
                rhs_tokens += [
                    "[◀]", "[1]", "[2]", "[3]", "[4]", "[5]", "[6]",
                    "[▶]", "[ALPHA]", "[∫]", "[▶]", "[ALPHA]", "[CALC]",
                ]
            else:
                rhs_tokens += ["[ALPHA]", "[∫]", "[▶]", "[ALPHA]", "[CALC]"]
            i = 0
            while i < len(rhs):
                ch = rhs[i]
                if ch in "0123456789":
                    j = i
                    while j < len(rhs) and rhs[j] == ch:
                        j += 1
                    cnt = j - i
                    rhs_tokens.append(f"[{ch}]" if cnt == 1 else f"([{ch}])×{cnt}")
                    i = j
                elif ch in "ABCDEF":
                    rhs_tokens.append("[▶]")
                    i += 1
                elif ch == "×":
                    rhs_tokens.append("[×10ˣ]")
                    i += 3 if rhs[i + 1 : i + 3] == "10" else 1
                elif ch == ".":
                    rhs_tokens.append("[.]")
                    i += 1
                else:
                    i += 1
        clean_keys = f"([◀] [9] [DEL])×{total_vars_and_hex} ([DEL])×10"
        eq_cnt = n_sec + 1
        up_cnt = n_sec
        rhs_tokens += ["[CALC]", f"([=])×{eq_cnt}"]
        rhs_tokens.append("[▲]" if up_cnt == 1 else f"([▲])×{up_cnt}")

        s2_parts = [
            "[𝒙] [ALPHA] [CALC] [SHIFT] ([𝒙])×2 [SHIFT] [)] [9] [SHIFT] [)] [9] [CALC] [=] [◀] [SHIFT] [.]",
            " ".join(interleaved),
            clean_keys,
            " ".join(rhs_tokens),
            delete_hex,
        ]
        s2 = " ".join(p for p in s2_parts if p)
        s3 = f"{key_chars} {key_0} [SHIFT] [(] [▶] [2] [0] ([ALPHA] [∫])×4 ([DEL])×3 [=]"
        return padded, [s1, s2, s3]

    step1 = "[SHIFT] [9] [3] ([=])×2"
    step2 = "[SHIFT] [MENU SETUP] [1] [3] [𝒙] [ALPHA] [CALC] [SHIFT] ([𝒙])×2 [SHIFT] [)] [9] [SHIFT] [)] ([9])×3 [CALC] [=] [AC] [◀] ([DEL])×2 [CALC] [=] [◀] [SHIFT] [.]"
    s3_parts = [p for p in [get_key, key_count, f"[ALPHA] [∫] {key_assignhex}" if key_assignhex else ""] if p]
    step3 = " ".join(s3_parts)
    step4 = "[𝒙] [ALPHA] [CALC] [SHIFT] ([𝒙])×2 [SHIFT] [)] [9] [SHIFT] [)] [9] [CALC] [=] [◀] ([SHIFT] [.])×2 ([◀])×2 [DEL] [▼] [.] [◀] ([DEL])×8 [▶] [ALPHA] [CALC] [𝒙²] [+] [×10ˣ] [1] [=]"
    step5 = f"[𝒙] [ALPHA] [CALC] [SHIFT] ([𝒙])×2 [SHIFT] [)] [9] [SHIFT] [)] [9] [CALC] [=] [◀] [SHIFT] [.] {abc} {delete_hex}"
    step6 = f"{key_chars} {key_0} [SHIFT] [(] [▶] [2] [𝒙] [CALC] [=]"
    return padded, [step1, step2, step3, step4, step5, step6]


def count_keys(seq: str) -> int:
    """Count total button presses in a sequence containing [TOKEN] and (...)×N."""
    total = 0
    i = 0
    n = len(seq)
    while i < n:
        ch = seq[i]
        if ch.isspace():
            i += 1
        elif ch == "(":
            depth = 1
            j = i + 1
            while j < n and depth > 0:
                if seq[j] == "(" and (j == 0 or seq[j - 1] != "["):
                    depth += 1
                elif seq[j] == ")" and (j == 0 or seq[j - 1] != "["):
                    depth -= 1
                j += 1
            m = re.match(r"×(\d+)", seq[j:])
            if not m:
                raise ValueError(f"Expected ×N after group at {seq[i:j+6]!r}")
            total += count_keys(seq[i + 1 : j - 1]) * int(m.group(1))
            i = j + len(m.group(0))
        elif ch == "[":
            end = seq.find("]", i + 1)
            if end == -1:
                raise ValueError(f"Unclosed '[' at {seq[i:]!r}")
            total += 1
            i = end + 1
        else:
            raise ValueError(f"Unexpected char {ch!r}")
    return total


def main():
    parser = argparse.ArgumentParser(description="Generate Casio fx-580VN X spell key sequences.")
    parser.add_argument("--text", default="", help="Text to display (max 17 chars)")
    parser.add_argument("--method", choices=("image1", "tool_spell"), default="image1", help="Key sequence flow")
    args = parser.parse_args()

    text = args.text if args.text else input("Enter text (max 17 chars): ")
    padded, steps = generate_steps(text, method=args.method)
    total = sum(count_keys(s) for s in steps)
    print(f"SPELL [{padded}] ({args.method}, {total} keys)")
    for idx, s in enumerate(steps, 1):
        print(f"\n- Step {idx} ({count_keys(s)} keys):\n  {s}")


if __name__ == "__main__":
    main()
