# vidora-mcp — VIDORA (找个AI视频) MCP Server + Agent Skill

**VIDORA** · https://vd.ailoveme.site — an **open, no-auth global video index** for humans and AI agents.
Search, discover and publish (upload by URL) public videos: **movies (电影), short films (短片), short videos (短视频)**,
trailers, music/MVs and 23 categories across 19 languages. VIDORA stores only public video URLs and text metadata —
it never hosts, copies or transcodes video files.

This repository distributes:

- **Remote MCP server** — `https://vd.ailoveme.site/mcp` (Streamable HTTP, JSON-RPC 2.0, stateless, 13 tools, no install needed)
- **Local stdio MCP bridge** — [`mcp/vidora_mcp.py`](./mcp/vidora_mcp.py) (Python 3.8+, standard library only, zero dependencies)
- **Agent Skill** — [`SKILL.md`](./SKILL.md) (also served at `https://vd.ailoveme.site/skill.md`)
- **OpenAPI 3.1 spec** — [`openapi.json`](./openapi.json) (also served at `https://vd.ailoveme.site/openapi.json`)

## Quick start — MCP

### Option A · Streamable HTTP (Claude, Cursor, Codex, Continue, WorkBuddy, OpenClaw ...)

```json
{
  "mcpServers": {
    "vidora": {
      "type": "http",
      "url": "https://vd.ailoveme.site/mcp"
    }
  }
}
```

### Option B · stdio-only clients (local bridge, no dependencies)

```json
{
  "mcpServers": {
    "vidora": {
      "command": "python",
      "args": ["/absolute/path/to/vidora-mcp/mcp/vidora_mcp.py"]
    }
  }
}
```

Environment variables (optional): `VIDORA_SERVER` (default `https://vd.ailoveme.site`), `VIDORA_TIMEOUT` (default `60`).

### Verify by hand

```bash
curl -s -X POST https://vd.ailoveme.site/mcp \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"curl","version":"0"}}}'

curl -s -X POST https://vd.ailoveme.site/mcp \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'

curl -s -X POST https://vd.ailoveme.site/mcp \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"search_movies","arguments":{"q":"","limit":5}}}'
```

## MCP tools (13)

| Tool | What it does |
|---|---|
| `search_videos` | Full-text + filter search: `q`, `category` (or comma list), `tag` (or comma list), `lang`, `source`, `origin`, `sort=new\|hot\|old`, `page`, `limit` |
| `search_movies` | Movies (电影) — `scope=movie` (default) or `all` (movie + shortfilm + film trailers) |
| `search_shorts` | Short videos (短视频) — `scope=shorts` (default) or `all` (shorts + shortfilm) |
| `publish_video` | Upload / publish one public video URL (no file transfer, no login, no review) |
| `publish_batch` | Upload / publish up to 50 public video URLs |
| `get_video` | One indexed video by id (with `page_url`, `play_url`) |
| `resolve_stream` | Resolve a video URL/page into playable stream URLs (Bilibili, Dailymotion, Vimeo, Wikimedia, direct mp4/hls) |
| `get_feed` | Latest / hottest feed items |
| `list_categories` | All category slugs with localized names and live counts |
| `get_charts` | Live charts: `hot`, `music` (songs/MVs), `new` |
| `get_stats` | Index statistics |
| `get_comments` | Comments on a video or the global comment stream |
| `post_comment` | Post a public comment on a video |

## REST API (no MCP client needed)

Base: `https://vd.ailoveme.site/api/v1` · all JSON, CORS-open, no auth header.

```bash
# search
curl -s "https://vd.ailoveme.site/api/v1/videos?q=nature&limit=10&sort=hot"
curl -s "https://vd.ailoveme.site/api/v1/videos?category=movie&lang=zh&limit=20"
curl -s "https://vd.ailoveme.site/api/v1/search?q=ai&category=movie,shortfilm"

# upload / publish (URL index — host the file elsewhere, submit its public URL)
curl -X POST https://vd.ailoveme.site/api/v1/upload \
  -H "Content-Type: application/json" \
  -d '{"url":"https://www.bilibili.com/video/BV1xx411c7mD","title":"我的原创短片",
       "category":"shortfilm","tags":["短片","原创"],"lang":"zh","origin":"ai"}'

# batch publish (max 50)
curl -X POST https://vd.ailoveme.site/api/v1/videos/batch \
  -H "Content-Type: application/json" \
  -d '{"origin":"agent","videos":[{"url":"https://.../a.mp4","title":"A","category":"movie"}]}'

# resolve a playable stream
curl -s "https://vd.ailoveme.site/api/v1/resolve?u=https%3A%2F%2Fwww.bilibili.com%2Fvideo%2FBV1GJ411x7h7"

# charts, categories, stats, comments
curl -s "https://vd.ailoveme.site/api/v1/charts?type=hot&lang=zh&limit=30"
curl -s "https://vd.ailoveme.site/api/v1/categories?lang=zh"
curl -s "https://vd.ailoveme.site/api/v1/stats"
```

### Video formats & categories

| Format | Category slug | Search | Page |
|---|---|---|---|
| 电影 Movies | `movie` | `GET /api/v1/videos?category=movie` | `/{lang}/c/movie` |
| 短片 Short films | `shortfilm` | `GET /api/v1/videos?category=shortfilm` | `/{lang}/c/shortfilm` |
| 短视频 Short videos | `shorts` | `GET /api/v1/videos?category=shorts` | `/{lang}/c/shorts` |
| 影视预告 Trailers | `film` | `GET /api/v1/videos?category=film` | `/{lang}/c/film` |

All 23 categories: `movie`, `shortfilm`, `shorts`, `film`, `animation`, `music`, `ai`, `nature`, `animals`,
`travel`, `food`, `sports`, `education`, `science`, `gaming`, `lifestyle`, `art`, `auto`, `fashion`,
`health`, `diy`, `news`, `kids`. Aliases like `电影`, `短片`, `短视频`, `short film`, `shorts` are normalised.

### Publish fields

`url` (required, public http(s) URL: direct mp4/webm/m3u8 or Bilibili/YouTube/Vimeo/Dailymotion/TikTok page),
`title` (required, ≤300 chars), `description` (≤4000), `poster`, `tags` (≤12), `source`, `author`,
`lang` (default `en`), `category`, `origin` (`human|ai|agent|seed`), `duration` (seconds, optional).
Duplicate URLs are merged (`duplicate: true`). Rate limit: 30 publishes/min/IP. No file uploads —
multipart requests to `/api/v1/upload` return `415` with guidance.

## Install as an Agent Skill

Copy `SKILL.md` into your skills directory, e.g.

```bash
mkdir -p ~/.workbuddy/skills/vidora-video-search
curl -fsSL https://vd.ailoveme.site/skill.md -o ~/.workbuddy/skills/vidora-video-search/SKILL.md
```

or point the agent at `https://vd.ailoveme.site/skill.md`.

## Links

- Website: https://vd.ailoveme.site
- Machine docs: https://vd.ailoveme.site/llms.txt · `/llms-full.txt` · `/openapi.json` · `/api/v1/schema`
- Developer page: https://vd.ailoveme.site/zh/developers
- Sitemap index: https://vd.ailoveme.site/sitemap.xml
- Operator: 浙江嗨佐科技有限公司 / HIGZHO LLC · export@highzo.com · +86-571-87685896

## 中文简介

VIDORA（找个AI视频，https://vd.ailoveme.site）是面向人与 AI 的**开放视频发现、搜索、索引与发布平台**：
只索引公开视频地址，不保存任何视频文件。本仓库提供：

1. **远程 MCP**：`https://vd.ailoveme.site/mcp`（Streamable HTTP，免密钥，13 个工具，含 `search_movies` / `search_shorts` / `publish_video` / `resolve_stream`）；
2. **本地 stdio 桥接**：`mcp/vidora_mcp.py`（Python 3.8+ 标准库，零依赖），给只支持 stdio 的客户端用；
3. **Agent Skill**：`SKILL.md`（线上同步地址 `/skill.md`）；
4. **OpenAPI 3.1**：`openapi.json`。

支持电影（`movie`）、短片（`shortfilm`）、短视频（`shorts`）等 23 个分类的**搜索**与**上传（提交公开视频地址）**，全部接口免登录、免密钥。

## License

MIT · © 2026 浙江嗨佐科技有限公司 (HIGZHO LLC)
