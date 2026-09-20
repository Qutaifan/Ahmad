"""
Reorganize Desktop and OneDrive root into _Projects / _Business / _Recipes / _Archives
"""
import os
import shutil
import stat

def make_folders(base):
    for f in ["_Projects", "_Business", "_Recipes", "_Archives"]:
        os.makedirs(os.path.join(base, f), exist_ok=True)

def is_recipe(name):
    n = name.lower()
    return any(k in n for k in [
        "recipe", "recpe", "recies", "xxrecipesxx", "sumer menu",
        "menueng", "pizzeria", "salads", "beverage", "resterunts sales",
        "stocktake", "reCIPES", "current recipes"
    ])

def is_business(name):
    n = name.lower()
    return any(k in n for k in [
        "sales", "mi_sales", "barcode", "retail", "item", "menueng",
        "stocktake form", "value", "academic calendar", "book",
        "polymarket", "polybot", "merged", "overview", "final_",
        "document.xlsx", "centro", "oracle", "scentromfp", "reserunts",
        "stock jaafre", "grillana", "ana2", "this recpe"
    ]) or n.endswith(".xlsx") or n.endswith(".xlsm")

def categorize(name, is_dir):
    n = name.lower()

    # Skip our own folders
    if name.startswith("_"):
        return None

    # Shortcuts / executables / temp / dlls → Archives
    if (not is_dir) and (n.endswith(".lnk") or n.endswith(".exe") or
                          n.startswith("~$") or n == "desktop.ini" or
                          n.endswith(".dll") or n.endswith(".ps1") or
                          n.endswith(".url")):
        return "_Archives"

    # Recipe indicators
    if is_dir and any(k in n for k in ["beverage", "reCIPES", "resterunts sales"]):
        return "_Recipes"
    if is_dir and "tor browser" in n:
        return "_Archives"
    if is_dir and "new folder" in n:
        return "_Archives"
    if is_dir and "mi_sales" in n:
        return "_Business"

    if is_recipe(n):
        return "_Recipes"

    # PDF docs
    if (not is_dir) and n.endswith(".pdf"):
        if "recipe" in n or "recpe" in n or "salads" in n:
            return "_Recipes"
        if "centro" in n or "oracle" in n or "scentromfp" in n:
            return "_Business"
        return "_Archives"

    # Excel / business data
    if (not is_dir) and (n.endswith(".xlsx") or n.endswith(".xlsm")):
        if is_recipe(n):
            return "_Recipes"
        return "_Business"

    # Word docs
    if (not is_dir) and n.endswith(".docx"):
        return "_Business"

    # Code/projects → Projects (only if it looks like a dev project)
    if is_dir and any(k in n for k in [
        "polymarket", "bot", "crypto", "bitcoin", "arb",
        "tiktok", "openboard", "mega", "apps-utilitys"
    ]):
        return "_Projects"

    # Default: folders → Archives, files → Archives
    if is_dir:
        return "_Archives"
    return "_Archives"

def organize(base, label):
    print(f"\n=== Organizing {label}: {base} ===")
    make_folders(base)

    moved = 0
    skipped = 0
    for item in sorted(os.listdir(base)):
        src = os.path.join(base, item)
        cat = categorize(item, os.path.isdir(src))
        if cat is None:
            skipped += 1
            continue

        dest = os.path.join(base, cat, item)
        if os.path.exists(dest):
            print(f"  SKIP (exists): {item} → {cat}/")
            skipped += 1
            continue

        try:
            shutil.move(src, dest)
            print(f"  MOVED: {item} → {cat}/")
            moved += 1
        except Exception as e:
            # Git hooks read-only workaround
            if "hooks" in str(e).lower() and os.path.isdir(src):
                git_hooks = os.path.join(src, ".git", "hooks")
                if os.path.exists(git_hooks):
                    for root, dirs, files in os.walk(git_hooks):
                        for f in files:
                            try:
                                os.chmod(os.path.join(root, f), stat.S_IWRITE)
                            except Exception:
                                pass
                try:
                    shutil.move(src, dest)
                    print(f"  MOVED (chmod fix): {item} → {cat}/")
                    moved += 1
                except Exception as e2:
                    print(f"  FAIL: {item} → {cat}/ — {e2}")
            else:
                print(f"  FAIL: {item} → {cat}/ — {e}")

    print(f"  Done: {moved} moved, {skipped} skipped")

if __name__ == "__main__":
    desktop = r"C:\Users\Ahmad\Desktop"
    onedrive = r"C:\Users\Ahmad\OneDrive - Qutaifan"

    organize(desktop, "Desktop")
    organize(onedrive, "OneDrive")
    print("\n=== All done ===")
