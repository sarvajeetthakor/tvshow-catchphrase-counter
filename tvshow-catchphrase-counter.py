import os
import re
from collections import defaultdict

# ---------------- Text Helpers ----------------

def normalize(text):
    """Lowercase everything and strip punctuation."""
    return re.sub(r"[^\w\s]", "", text.lower())

def fuzzy_count(lines, phrase):
    """
    Count lines where all words in the phrase appear in order,
    allowing other words in between (fuzzy matching).
    """
    words = normalize(phrase).split()
    if not words:
        return 0

    pattern = ".*".join(map(re.escape, words))
    regex = re.compile(pattern)
    return sum(1 for line in lines.splitlines() if regex.search(normalize(line)))


# ---------------- Subtitle Parsing ----------------

def read_srt(file_path):
    """Get all dialogue lines from a .srt, skip timestamps and indexes."""
    lines = []
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if line and not line.isdigit() and "-->" not in line:
                lines.append(line)
    return "\n".join(lines)


# ---------------- Main Processing ----------------

def process_show(root_dir, phrase):
    """
    Go through all seasons and episodes in order, count fuzzy occurrences of phrase.
    Episodes and seasons are numbered based on processing order.
    """
    results = []
    season_totals = defaultdict(int)
    show_total = 0

    # Find season folders and sort alphabetically
    season_folders = sorted(
        f for f in os.listdir(root_dir) if os.path.isdir(os.path.join(root_dir, f))
    )

    for season_index, season_name in enumerate(season_folders, start=1):
        season_path = os.path.join(root_dir, season_name)
        episode_files = sorted(f for f in os.listdir(season_path) if f.lower().endswith(".srt"))

        for episode_index, ep_file in enumerate(episode_files, start=1):
            path = os.path.join(season_path, ep_file)
            text = read_srt(path)
            count = fuzzy_count(text, phrase)

            if count > 0:
                results.append((season_index, episode_index, count))
                season_totals[season_index] += count
                show_total += count

    return results, season_totals, show_total


# ---------------- Reporting ----------------

def report(results, season_totals, show_total):
    if not results:
        print("\nNo episodes found with the catch phrase.")
        return

    print("\nEpisodes containing the catch phrase:")
    for season, episode, count in results:
        print(f"  Season {season}, Episode {episode}: {count}")

    print("\nSeason totals:")
    for season in sorted(season_totals):
        print(f"  Season {season}: {season_totals[season]}")

    print(f"\nShow total: {show_total}")


# ---------------- Entry Point ----------------

if __name__ == "__main__":
    print("=== Subtitle Catch Phrase Counter ===\n")

    root_dir = input("Enter TV show directory path: ").strip()
    phrase = input("Enter catch phrase: ").strip()

    if not os.path.isdir(root_dir):
        print("❌ Invalid directory path.")
        exit(1)
    if not phrase:
        print("❌ Catch phrase cannot be empty.")
        exit(1)

    results, season_totals, show_total = process_show(root_dir, phrase)
    report(results, season_totals, show_total)
