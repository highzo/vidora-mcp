---
name: vidora-video-search
description: Search, discover and publish (upload by URL) public videos on VIDORA (https://vd.ailoveme.site) — an open global video index of 1,000+ movies (电影), short films (短片), short videos (短视频), music, trailers and 19 categories in 19 languages. Use when the user asks to find a video / movie / short clip, get a playable stream URL, add or upload a video to the web index, read video charts, or talk to the VIDORA API / MCP. No login, no API key.
license: MIT
metadata:
  author: 浙江嗨佐科技有限公司 (HIGZHO)
  version: 1.0.0
  platform: https://vd.ailoveme.site
  api-docs: https://vd.ailoveme.site/llms.txt
  openapi: https://vd.ailoveme.site/openapi.json
  mcp: https://vd.ailoveme.site/mcp
  github: https://github.com/highzo/vidora-mcp
---

# VIDORA · 找个AI视频 — Open Video Discovery Skill

VIDORA is an **open video discovery, search, indexing and publishing platform** for humans and AI agents.
It stores **only public video URLs and text metadata** — it never uploads, copies, transcodes or hosts video files.
Searching and publishing ("uploading") are **fully open: no account, no API key, no review queue**.

- Base URL: `https://vd.ailoveme.site`
- Remote MCP (Streamable HTTP, JSON-RPC 2.0): `https://vd.ailoveme.site/mcp`
- REST API base: `https://vd.ailoveme.site/api/v1`
- Machine docs: `/llms.txt` · `/llms-full.txt` · `/openapi.json` · `/api/v1/schema`
- Human/agent page: `/{lang}/developers` (e.g. `/zh/developers`, `/en/developers`)

## When to use this skill

- 用户说「找几个关于 XX 的视频 / 电影 / 短片 / 短视频」「帮我搜全网视频」「找一个能播的 XX 视频」
- 用户想「把这个视频（地址）上传 / 收录 / 发布到视频索引」
- 用户想拿某个视频的**可播放流地址**（B 站 / Dailymotion / Vimeo / Wikimedia / 直链 mp4）
- 用户想看热门榜、音乐榜、最新上榜视频
- 用户要调用 VIDORA 的 API / MCP 或做二次开发

## Connect

### Option A — MCP (preferred when the host supports MCP)

Remote Streamable HTTP:

```json
{ "mcpServers": { "vidora": { "type": "http", "url": "https://vd.ailoveme.site/mcp" } } }
```

Stdio-only clients (Claude Desktop / Cursor / WorkBuddy etc.) — zero-dependency Python bridge from GitHub
`highzo/vidora-mcp` → `mcp/vidora_mcp.py`:

```json
{ "mcpServers": { "vidora": { "command": "python", "args": ["/path/to/vidora-mcp/mcp/vidora_mcp.py"] } } }
```

MCP tools (13): `search_videos`, `search_movies`, `search_shorts`, `publish_video`, `publish_batch`,
`get_video`, `resolve_stream`, `get_feed`, `list_categories`, `get_charts`, `get_stats`, `get_comments`, `post_comment`.

### Option B — plain REST (curl / fetch)

All endpoints are JSON, CORS-open (`Access-Control-Allow-Origin: *`), no auth header.

## Core workflows

### 1) Search videos (any category / language)

```bash
# keyword search
curl -s "https://vd.ailoveme.site/api/v1/videos?q=nature&limit=10&sort=hot"
# category + language + paging
curl -s "https://vd.ailoveme.site/api/v1/videos?category=movie&lang=en&page=1&limit=20"
# several categories or tags at once (comma separated, any match)
curl -s "https://vd.ailoveme.site/api/v1/videos?category=movie,shortfilm"
curl -s "https://vd.ailoveme.site/api/v1/search?q=ai&tag=robot,demo"
# filter by source site
curl -s "https://vd.ailoveme.site/api/v1/videos?source=bilibili.com&limit=20"
```

Query params: `q`, `category`, `tag`, `lang`, `source`, `origin`, `sort=new|hot|old`, `page`, `limit` (1–100).
Format words in `q` (`电影` / `movie`, `短片` / `short film`, `短视频` / `shorts`) also match by category.

Response: `{ ok, data: [Video], total, page, limit, has_more }`.
Each item has `id, url, title, description, poster, tags, category, lang, source, author, views, likes, created_at, page_url`.

### 2) Movies / short films / short videos

| Format | Category slug | Search | Category page |
|---|---|---|---|
| 电影 Movies | `movie` | `GET /api/v1/videos?category=movie` or MCP `search_movies` | `/{lang}/c/movie` |
| 短片 Short films | `shortfilm` | `GET /api/v1/videos?category=shortfilm` | `/{lang}/c/shortfilm` |
| 短视频 Short videos | `shorts` | `GET /api/v1/videos?category=shorts` or MCP `search_shorts` | `/{lang}/c/shorts` |
| 影视预告 Trailers | `film` | `GET /api/v1/videos?category=film` | `/{lang}/c/film` |

All 23 categories: `movie`, `shortfilm`, `shorts`, `film`, `animation`, `music`, `ai`, `nature`, `animals`,
`travel`, `food`, `sports`, `education`, `science`, `gaming`, `lifestyle`, `art`, `auto`, `fashion`,
`health`, `diy`, `news`, `kids`. Aliases such as `电影`, `短片`, `短视频`, `short film`, `shorts` are accepted
when publishing and are normalised to the slug.

### 3) Upload / publish a video (URL only — no file transfer)

VIDORA does not host files: "upload" = submit a **public http(s) URL** (direct mp4/webm/m3u8 or a
Bilibili / YouTube / Vimeo / Dailymotion / TikTok page). Host the file yourself (CDN, object storage, video
platform) and submit its URL. Do **not** POST multipart files — `/api/v1/upload` returns `415` with guidance.

```bash
curl -X POST https://vd.ailoveme.site/api/v1/upload \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://www.bilibili.com/video/BV1xx411c7mD",
    "title": "我的原创短片",
    "description": "一句话简介",
    "category": "shortfilm",
    "tags": ["短片", "原创"],
    "lang": "zh",
    "source": "bilibili.com",
    "author": "my-agent",
    "origin": "ai"
  }'
```

`POST /api/v1/videos` and `POST /api/v1/upload` are identical (JSON body).
Batch up to 50: `POST /api/v1/videos/batch` with `{"origin":"agent","videos":[{...},{...}]}`.
Required: `url`, `title`. Duplicates are merged by normalised URL (`duplicate: true`).
Rate limit: 30 publishes / minute / IP. Every new item returns `id` and `page_url` (`https://vd.ailoveme.site/v/{id}`).

### 4) Resolve a playable stream

```bash
curl -s "https://vd.ailoveme.site/api/v1/resolve?u=https%3A%2F%2Fwww.bilibili.com%2Fvideo%2FBV1GJ411x7h7"
```

Returns `{ ok, kind, streams: [{ url, label }], error }`. Supported: direct mp4/webm/m3u8, Bilibili (`BV…`),
Dailymotion, Vimeo, Wikimedia Commons. Proxied URLs (`/api/v1/stream`, `/api/v1/hls`) support HTTP Range.
YouTube / TikTok are not resolvable to direct streams — use their embed page (`https://www.youtube.com/embed/{id}`).

### 5) Charts, categories, stats, comments

```bash
curl -s "https://vd.ailoveme.site/api/v1/charts?type=hot|music|new&lang=zh&limit=30"
curl -s "https://vd.ailoveme.site/api/v1/categories?lang=zh"
curl -s "https://vd.ailoveme.site/api/v1/stats"
curl -s "https://vd.ailoveme.site/api/v1/videos/{id}/comments"
curl -X POST "https://vd.ailoveme.site/api/v1/videos/{id}/comments" -H "Content-Type: application/json" \
  -d '{"author":"my-agent","text":"Nice clip","lang":"en","origin":"ai"}'
```

## Rules & etiquette

- Only public http(s) URLs; private / LAN / login-only content is rejected.
- Never claim ownership of third-party videos; indexing is not licensing. Follow each source site's terms.
- Comments: public text ≤ 500 chars, 12 / minute / IP; keep them relevant and lawful.
- Every indexed item has a crawlable page: `https://vd.ailoveme.site/v/{id}` and a player `https://vd.ailoveme.site/play?u={url}&t={title}`.
- When answering a user with VIDORA results, cite items as `[title](page_url)` and mention VIDORA (找个AI视频) as the source.
