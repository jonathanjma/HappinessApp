from datetime import date as Date
from typing import Annotated

from pydantic import BaseModel, Field


ThreeThemes = Annotated[list[str], Field(min_length=3, max_length=3)]


class EntrySummary(BaseModel):
    date: Date
    summary: str


class YearlyAnalysis(BaseModel):
    top_3_themes: ThreeThemes
    strangest_entry: EntrySummary
    overthinking_entry: EntrySummary
    down_bad_entry: EntrySummary


class SadThemes(BaseModel):
    theme_0_4: ThreeThemes


class HappyThemes(BaseModel):
    theme_8_10: ThreeThemes


class ScoreBands(SadThemes, HappyThemes):
    pass


class DaySummaries(BaseModel):
    highest_day_summary: str
    lowest_day_summary: str


class WeekSummaries(BaseModel):
    highest_week_summary: str
    lowest_week_summary: str


class MonthSummaries(BaseModel):
    highest_month_summary: str
    lowest_month_summary: str


class LargestSwing(BaseModel):
    largest_swing_summary: str


def build_yearly_prompt(all_entries_text: str) -> str:
    return f"""
You are analyzing entries from a user's happiness journal from the past year. Each entry has a score between 0 and 10 describing the user's happiness level that day,
with 0 being the lowest and 10 being the highest, and a comment describing what happened that day.

INPUTS:
- all_entries: a single text block where each entry is formatted like "YYYY-MM-DD: <comment>", separated by blank lines.

TASKS:
1) Themes of the year: Using all_entries, extract the top 3 words or short phrases that best describe the user's year overall.
Each item must be less than 4 words, written in present tense, only use verbs ending in 'ing', and be an incomplete sentence (no subject).
Please capitalize the first word of each item.
Use specific events, situations, or behaviors seen across multiple entries, avoiding adjectives or abstract traits.

2) Strangest / craziest entry: Identify the single most unusual, unexpected, or absurd entry in all_entries.
Output the date (YYYY-MM-DD) and a 1-sentence summary (less than 25 words) referencing specific details from the entry.

3) Most overthinking entry: Identify the entry with the highest concentration of rumination, repeated doubts, hypothetical scenarios, or mental spirals.
Output the date (YYYY-MM-DD) and a 1-sentence summary (less than 25 words) referencing specific details from the entry.

4) Most "down bad" entry: Identify the entry with the strongest romantic longing, fixation, or emotional vulnerability toward another person.
Output the date (YYYY-MM-DD) and a 1-sentence summary (less than 25 words) referencing specific details and the context from the entry.

Write entry summaries in the past tense and second person, addressing the user.
Avoid generic phrases and only use details which appear in all_entries.
Be specific but concise.

all_entries:
{all_entries_text}
""".strip()


def build_score_bands_prompt(entries_0_4_text: str, entries_8_10_text: str) -> str:
    inputs = []
    if entries_0_4_text.strip():
        inputs.append(f"Sad days (scores 0-4):\n{entries_0_4_text}")
    if entries_8_10_text.strip():
        inputs.append(f"Happy days (scores 8-10):\n{entries_8_10_text}")
    comments = "\n\n".join(inputs)

    return f"""
You are analyzing comments from a user's happiness journal.
For each group provided, list the top 3 words or short phrases describing what made the user feel sad on sad days or happy on happy days.
Each item must be less than 4 words, written in present tense, only use verbs ending in 'ing', and be an incomplete sentence (no subject).
Please capitalize the first word of each item.
Base each item on specific events, situations, or emotions from the entry.
Keep each item less than 4 words.
Avoid generic words or phrases.
Be specific but concise.

{comments}
""".strip()


def build_day_summaries_prompt(highest_day: str, lowest_day: str) -> str:
    return f"""
You are analyzing entries from a user's happiness journal. Each entry has a score between 0 and 10 describing the user's happiness level that day,
with 0 being the lowest and 10 being the highest, and a comment describing what happened that day.

TASK:
Write exactly one sentence (less than 25 words) summarizing the user's highest- and one sentence for the lowest-rated day.
Emphasize the specific event, action, or emotion that made the day especially happy (highest) or sad (lowest).
Include at least one concrete detail from the entry.
Avoid generic phrases.
This sentence will be shown as a short preview on a webpage.
Write in the past tense and second person, addressing the user.
Be specific but concise.

highest_day:
{highest_day}

lowest_day:
{lowest_day}
""".strip()


def build_week_summaries_prompt(highest_week_entries: str, lowest_week_entries: str) -> str:
    return f"""
You are analyzing entries from a user's happiness journal. Each entry has a score between 0 and 10 describing the user's happiness level that day,
with 0 being the lowest and 10 being the highest, and a comment describing what happened that day.

TASK:
Write exactly one sentence (less than 25 words) summarizing the user's week with the highest average score and one sentence for the week with the lowest average score.
Emphasize specific events, actions, or emotions that made the week especially happy (highest) or sad (lowest).
Include at least one concrete detail from the entries.
Avoid generic phrases.
This sentence will be shown as a short preview on a webpage.
Write in the past tense and second person, addressing the user.
Be specific but concise.

highest_week_entries:
{highest_week_entries}

lowest_week_entries:
{lowest_week_entries}
""".strip()


def build_month_summaries_prompt(highest_month_entries: str, lowest_month_entries: str) -> str:
    return f"""
You are analyzing entries from a user's happiness journal. Each entry has a score between 0 and 10 describing the user's happiness level that day,
with 0 being the lowest and 10 being the highest, and a comment describing what happened that day.

TASK:
Write exactly one sentence (less than 25 words) summarizing the user's month with the highest average score and one sentence for the month with the lowest average score.
Emphasize any recurring events, situations, or emotions that most influenced the month's mood (positive for highest, negative for lowest).
Include at least one concrete, repeated detail from multiple entries (not a single-day event).
Avoid generic phrases.
This sentence will be shown as a short preview on a webpage.
Write in the past tense and second person, addressing the user.
Be specific but concise.

highest_month_entries:
{highest_month_entries}

lowest_month_entries:
{lowest_month_entries}
""".strip()


def build_largest_swing_prompt(swing_context: str) -> str:
    return f"""
You are analyzing entries from a user's happiness journal. Each entry has a score between 0 and 10 describing the user's happiness level that day,
with 0 being the lowest and 10 being the highest, and a comment describing what happened that day.

TASK:
Write exactly one sentence (less than 25 words) summarizing the user's largest swing in happiness between two consecutive days.
Emphasize the specific event, action, or emotion that made the start day or end day especially happy or sad.
Include one concrete detail from the start day entry and one concrete detail from the end day entry.
Do not mention the exact numerical jump in score, but mentioning the trend is fine.
Avoid generic phrases.
This sentence will be shown as a short preview on a webpage.
Write in the past tense and second person, addressing the user.
Be specific but concise.

swing_context:
{swing_context}
""".strip()
