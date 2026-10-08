# X Studio AntiGravity — OS Automation Repo

**نسخه:** 1.0 · **تاریخ:** ۸ اکتبر ۲۰۲۶ · **Owner:** محدثه (دانش) + پیمان (کیفیت)

این ریپو لایه اتوماسیون X Studio است، پیاده‌سازی‌شده روی زیرساخت موجود پروژه
**XStudio-AntiGravity** (OpenClaw Gateway + ایجنت xstudio) — طبق اسناد راهبردی
(Executive Operational Plan v2.1 · Multi-Model Strategic Plan v2.0 · Deep SOPs · n8n Workflows).

## معماری اجرایی (واقعی، نه پیشنهادی)

```
[فرم / پیام / ایمیل]
        ↓
  OpenClaw Gateway (ws://127.0.0.1:18789 — running)
        ↓
  Runtime Router (configs/runtime-router.yaml — D-10)
        ↓
  ┌──────────────────────────┬─────────────────────────┬──────────────────┐
  │ nvidia/nemotron-3-ultra  │ 1xai/claude-sonnet-4-6  │ ollama/hermes3:3b│
  │ (استدلال · 0-cost)       │ (خلاقیت · پروکسی)       │ (حجمی/حساس · محلی)│
  └──────────────────────────┴─────────────────────────┴──────────────────┘
        ↓
  Skill Execution (skillها در .agents/skills/ پروژه AntiGravity)
        ↓
  Human Approval (تأیید Brief، انتخاب کانسپت، رد/قبول حساس)
        ↓
  خروجی + Knowledge Core (این ریپو)
```

## ساختار

```
x-studio-os/
├── configs/
│   ├── runtime-router.yaml     # D-10 — routes + decision fabric + benchmark
│   └── models.yaml             # Runtime Access & Cost Matrix v1.0
├── sops/20-sops.md             # ۲۰ SOP اولویت‌دار اجرایی
├── workflows/n8n/              # ۵ ورک‌فلو JSON (قابل import در n8n)
│   ├── wf1-lead-intake.json            (فاز ۱ — اولویت ۱)
│   ├── wf2-proposal-followup.json      (فاز ۱ — اولویت ۲)
│   ├── wf4-auto-knowledge-capture.json (فاز ۱ — اولویت ۳)
│   ├── wf3-weekly-retainer-report.json (فاز ۲)
│   └── wf5-monthly-model-benchmark.json(فاز ۲)
├── templates/                  # discovery · proposal · feedback · onboarding
├── prompts/library.md          # کتابخانه پرامپت چندمدلی نسخه‌بندی‌شده (SOP-12)
├── crm/                        # leads · projects · proposals · change-requests (JSON سبک)
├── inbox/leads/ · inbox/discovery/   # ورودی‌های خام (trigger اتوماسیون‌ها)
├── knowledge/                  # Knowledge Core (SOP-11 · SOP-15)
├── benchmarks/                 # نتایج benchmark ماهانه (SOP-13)
├── scripts/
│   ├── router.py               # resolve مدل برای task type
│   ├── runtime.py              # کلاینت مدل (OpenAI-compatible + ollama)
│   ├── skill-run.py            # اجرای skill با fallback chain + لاگ
│   ├── run-benchmark.py        # benchmark ۳ مدل (SOP-13)
│   └── backup-knowledge.py     # git backup خودکار (SOP-15)
└── logs/                       # لاگ executionها (execution_id یکتا)
```

## skillهای X Studio (نصب‌شده در پروژه AntiGravity)

مسیر: `C:/Users/Mohan/Documents/XStudio-AntiGravity/.agents/skills/` — قابل اجرا توسط
ایجنت xstudio و همه sessionهای پروژه:

| Skill | SOP | preferred | fallback |
|-------|-----|-----------|----------|
| lead-qualify | 01 | nvidia/nemotron-3.5-lightning-30b | ollama/hermes3:3b |
| brief-generator | 04 | nvidia/nemotron-3.5-lightning-30b | ollama/hermes3:3b |
| strategy-analysis | 06 | nvidia/nemotron-3.5-lightning-30b | ollama/hermes3:3b |
| concept-generator | 06 | nvidia/nemotron-3.5-lightning-30b | ollama/hermes3:3b |
| qa-checker | 09 | ollama/hermes3:3b | nvidia/nemotron-3.5-lightning-30b |
| knowledge-capture | 11 | ollama/hermes3:3b | nvidia/nemotron-3.5-lightning-30b |

**نتیجه Benchmark اکتبر ۲۰۲۶ (SOP-13):** میانگین امتیاز — hermes3:3b: ۸۳ · Lightning-30b: ۷۹ · Ultra-550b: ۷۴.
**نکته امنیتی کشف‌شده:** provider `1xai` بدون API key ثبت شده (HTTP 401) — تا ست‌شدن کلید از router حذف است.

## استفاده سریع

```bash
cd C:/Users/Mohan/XStudio-AntiGravity-OS

# resolve مدل برای یک task
python scripts/router.py strategy --all

# اجرای یک skill روی مدل preferred (با fallback خودکار)
python scripts/skill-run.py brief-generator --input "خلاصه discovery..." --out out.md

# benchmark ماهانه (SOP-13)
python scripts/run-benchmark.py --quick

# backup دانش (SOP-15)
python scripts/backup-knowledge.py
```

## اتوماسیون‌های OpenClaw فعال

| اتوماسیون | Schedule | SOP | عملکرد |
|-----------|----------|-----|--------|
| xstudio-lead-intake | هر ۱۰ دقیقه (watcher) | 01 | سرنخ‌های inbox → lead-qualify → crm |
| xstudio-proposal-followup | روزانه ۱۰:۰۰ | 03 | Proposalهای ۴۸h بی‌پاسخ → پیگیری |
| xstudio-knowledge-capture | روزانه ۱۸:۰۰ | 11 | پروژه‌های Completed → Knowledge Package |
| xstudio-model-benchmark | روز ۱ هر ماه ۰۹:۰۰ | 13 | benchmark ۳ مدل → گزارش + router |
| xstudio-knowledge-backup | شنبه‌ها ۲۰:۰۰ | 15 | git snapshot کل Knowledge Core |

## اولویت اجرای فنی (طبق سند Automation §۸) — وضعیت

| اولویت | اقدام | وضعیت |
|--------|-------|-------|
| ۱ | OpenClaw Gateway پایدار | ✅ running (پروب 200) |
| ۲ | اتصال مدل‌ها به OpenClaw | ✅ nvidia + 1xai + ollama فعال |
| ۳ | ۶ Skill اول | ✅ نصب شد |
| ۴ | ورک‌فلو Lead to Brief | ✅ JSON + اتوماسیون |
| ۵ | ۱۰+ SOP | ✅ ۲۰ SOP |
| ۶ | ساختار مخزن | ✅ این ریپو |
| ۷ | Benchmark اولیه | ✅ اسکریپت + quick mode |

## اصول غیرقابل مذاکره (از اسناد راهبردی)

1. **Model-Agnostic First** — مدل‌ها فقط در configs/runtime-router.yaml عوض می‌شوند
2. **Outcome over Model** — مشتری نتیجه می‌خرد
3. **Human-in-the-Loop Mandatory** — تأیید Brief، انتخاب کانسپت، ردهای حساس
