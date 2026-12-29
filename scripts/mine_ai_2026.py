#!/usr/bin/env python3
"""
2026 AI Year-End Clean Evidence Pack Miner (100% local, zero upload).
Filters out cron/automated prompts and pasted code/doc noise so stats reflect real human chats.
Supports:
  - ChatGPT / Claude exported conversations.json (or .zip containing it)
  - Claude Code (~/.claude/projects/**/*.jsonl)
  - Codex (~/.codex/history.jsonl & ~/.codex/sessions/**/*.jsonl)
  - Antigravity (~/.gemini/antigravity/brain/*/.system_generated/logs/transcript.jsonl)
"""

import argparse
import datetime
import json
import re
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

POLITE_RE = re.compile(r"(请|谢谢|感谢|麻烦|辛苦|拜托|劳驾|please|thanks|thank you)", re.I)
REJECT_RE = re.compile(r"(不要|不对|重写|再改|不行|重来|错了吧|搞错了|别这样|不要这样|重做|换一个)", re.I)
AI_APOLOGY_RE = re.compile(r"(抱歉|对不起|非常抱歉|不好意思|你说得对|您说得对|我的错|我确实|sorry|apologize|my mistake)", re.I)
CONTINUE_ONLY_RE = re.compile(
    r"^(继续|继续吧|请继续|继续啊|继续说|继续写|接着说|接着写|往下说|不对|重写|好|好的|嗯|ok|continue|go on)[。.!！~～?？]*$",
    re.I,
)
LIE_FLAT_RE = re.compile(r"(累了|躺平|辞职|不想干|不想上班|摆烂|好困|想睡|emo|崩溃|烦死了)", re.I)
HUSTLE_RE = re.compile(r"(搞钱|方案|优化|上线|复盘|重构|发布|爆款|选题|变现|增长|冲|迭代)", re.I)
IMPATIENT_RE = re.compile(r"(还没好|怎么又|为什么|不对|你不是|到底|能不能|别给我|重写|再改|求你|救命|崩溃|辞职|搞钱|丑|AI味|屁话|废话)")
CRON_RE = re.compile(r"^(执行每晚|定时|cron|heartbeat|\[Notice\]|<SYSTEM_MESSAGE>)", re.I)
CODE_FENCE_RE = re.compile(r"```[\s\S]*?```")
URL_RE = re.compile(r"https?://\S+")

ROLE_KEYWORDS = {
    "商业模式 / 战略军师": re.compile(r"(商业|变现|市场|产品|mvp|用户|转化|定位|竞品|护城河)", re.I),
    "万能资料 / 翻译整理员": re.compile(r"(总结|翻译|整理|提炼|文档|表格|归档|目录|飞书|会议)", re.I),
    "视觉审美 / 艺术指导": re.compile(r"(排版|配色|字体|设计感|画风|插画|提示词|prompt|生图|视觉|审美)", re.I),
    "全栈程序员 / 修 Bug 苦力": re.compile(r"(代码|报错|bug|react|python|vite|css|html|api|脚本|编译|部署|git)", re.I),
    "小红书 / 内容爆款策划": re.compile(r"(小红书|公众号|爆款|选题|标题|封面|海报|文案|流量|刷屏|点赞)", re.I),
    "深夜情感 / 心理树洞": re.compile(r"(焦虑|内耗|难过|开心|纠结|感情|压力|睡不着|迷茫|情绪)", re.I),
}


def parse_ts(val: Any) -> float:
    if val is None:
        return 0.0
    if isinstance(val, (int, float)):
        return float(val / 1000.0 if val > 1e12 else val)
    if isinstance(val, str):
        s = val.strip()
        if not s:
            return 0.0
        try:
            return datetime.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
        except Exception:
            return 0.0
    return 0.0


def extract_text(content: Any) -> str:
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                t = item.get("text") or item.get("content")
                if isinstance(t, str):
                    parts.append(t)
        return "\n".join(parts).strip()
    if isinstance(content, dict):
        parts = content.get("parts")
        if isinstance(parts, list):
            return "\n".join(p for p in parts if isinstance(p, str)).strip()
        t = content.get("text")
        if isinstance(t, str):
            return t.strip()
    return ""


def strip_pasted_noise(text: str) -> str:
    """Remove fenced code blocks and URLs so keyword/punctuation stats reflect human speech."""
    cleaned = CODE_FENCE_RE.sub(" ", text)
    cleaned = URL_RE.sub(" ", cleaned)
    return cleaned.strip()


def load_conversations_json(data: Any, source_label: str) -> list[dict[str, Any]]:
    convs = data if isinstance(data, list) else (data.get("conversations", []) if isinstance(data, dict) else [])
    messages = []
    for idx, conv in enumerate(convs):
        if not isinstance(conv, dict):
            continue
        conv_id = f"{source_label}:{conv.get('id') or conv.get('uuid') or idx}"
        title = str(conv.get("title") or conv.get("name") or "").strip()
        mapping = conv.get("mapping")
        if isinstance(mapping, dict):
            for node in mapping.values():
                msg = (node or {}).get("message")
                if not isinstance(msg, dict):
                    continue
                role = (msg.get("author") or {}).get("role")
                if role not in ("user", "assistant"):
                    continue
                text = extract_text(msg.get("content"))
                ts = parse_ts(msg.get("create_time") or conv.get("create_time") or conv.get("update_time"))
                if text and ts > 0:
                    messages.append({"conv_id": conv_id, "title": title, "role": role, "text": text, "ts": ts, "source": source_label})
        chat_msgs = conv.get("chat_messages")
        if isinstance(chat_msgs, list):
            for msg in chat_msgs:
                if not isinstance(msg, dict):
                    continue
                sender = msg.get("sender")
                role = "user" if sender == "human" else ("assistant" if sender == "assistant" else None)
                if not role:
                    continue
                text = extract_text(msg.get("text") or msg.get("content"))
                ts = parse_ts(msg.get("created_at") or conv.get("created_at") or conv.get("updated_at"))
                if text and ts > 0:
                    messages.append({"conv_id": conv_id, "title": title, "role": role, "text": text, "ts": ts, "source": source_label})
    return messages


def load_jsonl_transcript(path: Path) -> list[dict[str, Any]]:
    messages = []
    fallback_ts = path.stat().st_mtime
    fname = path.name.lower()
    if fname in ("events.jsonl", "session_index.jsonl", "transcription-history.jsonl"):
        return []

    is_codex_rollout = fname.startswith("rollout-")
    try:
        with path.open("r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                if not line or len(line) < 20:
                    continue
                # Fast pre-filter: skip massive tool-output / base64 lines before json.loads
                if is_codex_rollout:
                    if '"UserMessage"' not in line and '"AgentMessage"' not in line and '"user_message"' not in line:
                        continue
                else:
                    if (
                        '"USER_EXPLICIT"' not in line
                        and '"PLANNER_RESPONSE"' not in line
                        and '"session_id"' not in line
                        and '"user"' not in line
                        and '"assistant"' not in line
                    ):
                        continue

                try:
                    obj = json.loads(line)
                except Exception:
                    continue
                if not isinstance(obj, dict):
                    continue

                # Format 1: Codex rollout event_msg -> UserMessage / AgentMessage / user_message
                msg_type = obj.get("type")
                if msg_type == "event_msg":
                    payload = obj.get("payload") or {}
                    p_type = payload.get("type")
                    cid = f"codex:{payload.get('thread_id') or path.stem}"
                    ts = parse_ts(obj.get("timestamp")) or fallback_ts

                    if p_type == "item_completed":
                        item = payload.get("item") or {}
                        i_type = item.get("type")
                        if i_type == "UserMessage":
                            text = extract_text(item.get("content"))
                            if text:
                                messages.append({
                                    "conv_id": cid,
                                    "title": "",
                                    "role": "user",
                                    "text": text,
                                    "ts": ts,
                                    "source": "Codex",
                                })
                        elif i_type == "AgentMessage":
                            text = extract_text(item.get("content"))
                            if text:
                                messages.append({
                                    "conv_id": cid,
                                    "title": "",
                                    "role": "assistant",
                                    "text": text,
                                    "ts": ts,
                                    "source": "Codex",
                                })
                    elif p_type == "user_message":
                        text = extract_text(payload.get("message") or payload.get("text"))
                        if text:
                            messages.append({
                                "conv_id": cid,
                                "title": "",
                                "role": "user",
                                "text": text,
                                "ts": ts,
                                "source": "Codex",
                            })
                    continue

                # Format 2: Codex history.jsonl
                if "session_id" in obj and "text" in obj and "ts" in obj:
                    text = str(obj.get("text") or "").strip()
                    ts = parse_ts(obj.get("ts"))
                    if text and ts > 0:
                        messages.append({
                            "conv_id": f"codex:{obj['session_id']}",
                            "title": "",
                            "role": "user",
                            "text": text,
                            "ts": ts,
                            "source": "Codex",
                        })
                    continue

                # Format 3: Antigravity transcript.jsonl
                msg_source = obj.get("source")
                agy_cid = f"agy:{path.parent.parent.parent.name}"
                if msg_type == "USER_INPUT" and msg_source == "USER_EXPLICIT":
                    raw_c = extract_text(obj.get("content"))
                    m = re.search(r"<USER_REQUEST>\s*([\s\S]*?)\s*</USER_REQUEST>", raw_c)
                    text = (m.group(1) if m else raw_c).strip()
                    ts = parse_ts(obj.get("created_at")) or fallback_ts
                    if text and not text.startswith("<SYSTEM_MESSAGE>"):
                        messages.append({
                            "conv_id": agy_cid,
                            "title": "",
                            "role": "user",
                            "text": text,
                            "ts": ts,
                            "source": "Antigravity",
                        })
                    continue

                if msg_type == "PLANNER_RESPONSE" and msg_source == "MODEL":
                    text = extract_text(obj.get("response") or obj.get("content") or obj.get("text"))
                    ts = parse_ts(obj.get("created_at")) or fallback_ts
                    if text:
                        messages.append({
                            "conv_id": agy_cid,
                            "title": "",
                            "role": "assistant",
                            "text": text,
                            "ts": ts,
                            "source": "Antigravity",
                        })
                    continue

                # Format 4: Claude Code jsonl (type == "user" / "assistant" with message.content)
                if msg_type in ("user", "assistant") and isinstance(obj.get("message"), dict):
                    text = extract_text(obj["message"].get("content"))
                    ts = parse_ts(obj.get("timestamp")) or fallback_ts
                    if text:
                        messages.append({
                            "conv_id": f"claude-code:{obj.get('sessionId') or path.stem}",
                            "title": "",
                            "role": msg_type,
                            "text": text,
                            "ts": ts,
                            "source": "Claude Code",
                        })
                    continue
    except Exception:
        pass
    return messages


def collect_messages(paths: list[str]) -> list[dict[str, Any]]:
    all_msgs: list[dict[str, Any]] = []
    for raw_p in paths:
        p = Path(raw_p).expanduser()
        if not p.exists():
            continue
        if p.is_file():
            if p.suffix.lower() == ".zip":
                with zipfile.ZipFile(p, "r") as zf:
                    for name in zf.namelist():
                        if name.endswith(".json") and "conversation" in name.lower():
                            data = json.loads(zf.read(name).decode("utf-8", errors="ignore"))
                            all_msgs.extend(load_conversations_json(data, p.name))
            elif p.suffix.lower() == ".json":
                data = json.loads(p.read_text(encoding="utf-8", errors="ignore"))
                all_msgs.extend(load_conversations_json(data, p.name))
            elif p.suffix.lower() == ".jsonl":
                all_msgs.extend(load_jsonl_transcript(p))
        elif p.is_dir():
            for fp in p.rglob("*.json"):
                if "conversations" in fp.name.lower():
                    try:
                        data = json.loads(fp.read_text(encoding="utf-8", errors="ignore"))
                        all_msgs.extend(load_conversations_json(data, fp.name))
                    except Exception:
                        pass
            for fp in p.rglob("*.zip"):
                if any(k in fp.name.lower() for k in ("chatgpt", "claude", "openai", "export", "conversation")):
                    try:
                        with zipfile.ZipFile(fp, "r") as zf:
                            for name in zf.namelist():
                                if name.endswith(".json") and "conversation" in name.lower():
                                    data = json.loads(zf.read(name).decode("utf-8", errors="ignore"))
                                    all_msgs.extend(load_conversations_json(data, fp.name))
                    except Exception:
                        pass
            for fp in p.rglob("*.jsonl"):
                all_msgs.extend(load_jsonl_transcript(fp))
    return all_msgs


DEFAULT_AUTO_PATHS = [
    "~/.codex",
    "~/.claude",
    "~/.gemini/antigravity/brain",
    "~/Downloads",
]


def discover_default_paths() -> list[str]:
    found = []
    for raw in DEFAULT_AUTO_PATHS:
        p = Path(raw).expanduser()
        if p.exists():
            found.append(str(p))
    return found


def analyze(messages: list[dict[str, Any]], year: int | None) -> dict[str, Any]:
    if not messages:
        return {
            "error": "未在本机默认目录找到可解析的 AI 对话记录",
            "checked_locations": DEFAULT_AUTO_PATHS,
            "next_step_guide": "如果你想测网页版 ChatGPT / Claude，请先在网页端「设置 → 数据控制 → 导出数据」下载 .zip 到 ~/Downloads 后再运行本脚本；或直接把导出包路径传给本脚本。",
        }

    if year is None:
        year_counts = Counter(datetime.datetime.fromtimestamp(m["ts"]).year for m in messages if m["role"] == "user")
        year = year_counts.most_common(1)[0][0] if year_counts else datetime.datetime.now().year

    year_msgs = [m for m in messages if datetime.datetime.fromtimestamp(m["ts"]).year == year]
    if not year_msgs:
        latest_year = max(datetime.datetime.fromtimestamp(m["ts"]).year for m in messages)
        year = latest_year
        year_msgs = [m for m in messages if datetime.datetime.fromtimestamp(m["ts"]).year == year]

    # Filter automated cron prompts from user messages
    user_msgs = [m for m in year_msgs if m["role"] == "user" and not CRON_RE.search(m["text"])]
    asst_msgs = [m for m in year_msgs if m["role"] == "assistant"]

    if not user_msgs:
        return {"error": f"{year} 年未找到有效真人对话消息"}

    total_chars = sum(len(m["text"]) for m in user_msgs) + sum(len(m["text"]) for m in asst_msgs)
    human_typed_chars = sum(len(strip_pasted_noise(m["text"])) for m in user_msgs if len(m["text"]) <= 1200)

    by_day = Counter()
    by_day_samples: dict[str, list[str]] = defaultdict(list)
    by_conv = Counter()
    by_conv_title: dict[str, str] = {}
    monthly_msgs = Counter()
    monthly_continue = Counter()
    monthly_topics: dict[int, list[str]] = defaultdict(list)
    hourly = Counter()

    short_cmds = Counter()
    polite_cnt = 0
    reject_cnt = 0
    apology_cnt = 0
    q_marks = 0
    exclam_marks = 0
    ellipsis_marks = 0
    lie_flat_cnt = 0
    hustle_cnt = 0
    role_hits = Counter()

    latest_night_score = -1
    latest_night_info = None
    impatient_quotes = []

    min_ts = min(m["ts"] for m in user_msgs)
    max_ts = max(m["ts"] for m in user_msgs)

    for m in user_msgs:
        dt = datetime.datetime.fromtimestamp(m["ts"])
        day_str = dt.strftime("%Y-%m-%d")
        txt = m["text"]
        clean_speech = strip_pasted_noise(txt)
        is_pasted_wall = len(txt) > 1200
        one_line = re.sub(r"\s+", " ", clean_speech).strip()

        by_day[day_str] += 1
        if len(by_day_samples[day_str]) < 4 and 6 <= len(one_line) <= 80:
            by_day_samples[day_str].append(one_line[:50])

        by_conv[m["conv_id"]] += 1
        if m["conv_id"] not in by_conv_title:
            by_conv_title[m["conv_id"]] = m.get("title") or one_line[:40]
            if m.get("title") and len(monthly_topics[dt.month]) < 5 and m["title"] not in monthly_topics[dt.month]:
                monthly_topics[dt.month].append(m["title"])

        monthly_msgs[dt.month] += 1
        hourly[dt.hour] += 1

        if CONTINUE_ONLY_RE.match(one_line):
            cmd = re.sub(r"[。.!！~～?？]+$", "", one_line).lower()
            short_cmds[cmd] += 1
            if "继续" in cmd or "continue" in cmd:
                monthly_continue[dt.month] += 1

        # Only count speech habits on real human messages (not pasted 5000-char docs!)
        if not is_pasted_wall:
            polite_cnt += len(POLITE_RE.findall(clean_speech))
            reject_cnt += len(REJECT_RE.findall(clean_speech))
            q_marks += clean_speech.count("?") + clean_speech.count("？")
            exclam_marks += clean_speech.count("!") + clean_speech.count("！")
            ellipsis_marks += clean_speech.count("……") + clean_speech.count("...")
            lie_flat_cnt += len(LIE_FLAT_RE.findall(clean_speech))
            hustle_cnt += len(HUSTLE_RE.findall(clean_speech))

            for role_name, rx in ROLE_KEYWORDS.items():
                if rx.search(clean_speech):
                    role_hits[role_name] += 1

            if 6 <= len(one_line) <= 38 and IMPATIENT_RE.search(one_line):
                if one_line not in impatient_quotes and len(impatient_quotes) < 20:
                    impatient_quotes.append(one_line)

        night_rank = (1000 + dt.hour * 60 + dt.minute) if dt.hour < 5 else (dt.hour * 60 + dt.minute - 1200 if dt.hour >= 22 else -1)
        if night_rank > latest_night_score and 4 <= len(one_line) <= 80:
            latest_night_score = night_rank
            latest_night_info = {
                "date": day_str,
                "time": dt.strftime("%H:%M"),
                "snippet": one_line[:60],
            }

    for m in asst_msgs:
        if AI_APOLOGY_RE.search(m["text"][:300]):
            apology_cnt += 1

    peak_day, peak_day_cnt = by_day.most_common(1)[0] if by_day else ("N/A", 0)
    longest_conv_id, longest_conv_turns = by_conv.most_common(1)[0] if by_conv else ("N/A", 0)
    peak_hour, peak_hour_cnt = hourly.most_common(1)[0] if hourly else (0, 0)

    return {
        "year": year,
        "date_range": f"{datetime.datetime.fromtimestamp(min_ts).strftime('%m.%d')} — {datetime.datetime.fromtimestamp(max_ts).strftime('%m.%d')}",
        "sources": sorted(set(m["source"] for m in user_msgs)),
        "total_conversations": len(by_conv),
        "user_messages": len(user_msgs),
        "assistant_messages": len(asst_msgs),
        "total_chars_all": total_chars,
        "human_typed_chars_clean": human_typed_chars,
        "wan_chars_all": round(total_chars / 10000, 1),
        "essay800_count": round(total_chars / 800),
        "threebody_books": round(total_chars / 880000, 1),
        "latest_night": latest_night_info,
        "peak_day": {"date": peak_day, "user_messages": peak_day_cnt, "samples": by_day_samples[peak_day]},
        "longest_conversation": {"turns": longest_conv_turns, "title_or_sample": by_conv_title.get(longest_conv_id, "")},
        "short_cmds_top": short_cmds.most_common(8),
        "polite_vs_reject_clean": {"polite": polite_cnt, "reject": reject_cnt},
        "ai_apologies": apology_cnt,
        "punctuation_clean": {"question_marks": q_marks, "exclamation_marks": exclam_marks, "ellipsis": ellipsis_marks},
        "lie_flat_vs_hustle_clean": {"lie_flat": lie_flat_cnt, "hustle": hustle_cnt},
        "ai_part_time_jobs": role_hits.most_common(6),
        "impatient_quote_candidates": impatient_quotes[:15],
        "peak_hour": {"hour": peak_hour, "count": peak_hour_cnt},
        "monthly_overview": {
            f"{m:02d}": {
                "messages": monthly_msgs[m],
                "continue": monthly_continue[m],
                "sample_titles": monthly_topics[m],
            }
            for m in range(1, 13)
            if monthly_msgs[m] > 0
        },
    }


def main():
    parser = argparse.ArgumentParser(
        description="Zero-config local AI Wrapped evidence miner (auto-discovers Codex/Claude/Antigravity/Downloads when no paths are passed)."
    )
    parser.add_argument(
        "paths",
        nargs="*",
        help="Optional files or directories to scan (zip, json, jsonl). Omit to auto-discover local AI logs and ~/Downloads exports.",
    )
    parser.add_argument(
        "--year",
        type=int,
        default=None,
        help="Target year (default: auto-select the year with the most user messages)",
    )
    args = parser.parse_args()

    scan_paths = args.paths if args.paths else discover_default_paths()
    msgs = collect_messages(scan_paths)
    report = analyze(msgs, args.year)
    if "error" not in report:
        report["auto_discovered"] = not bool(args.paths)
        report["web_ai_note"] = (
            "本脚本已自动汇总本机可读的 AI 对话记录（Codex / Claude Code / Antigravity 及 ~/Downloads 中的官方导出包）。"
            "网页版 ChatGPT / 豆包 / DeepSeek 记录保存在云端，如需纳入统计，请先在网页端导出 conversations.json 放入 ~/Downloads 后重新运行。"
        )
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
