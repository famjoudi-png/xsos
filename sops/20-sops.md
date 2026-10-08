# X Studio — ۲۰ SOP اولویت‌دار (نسخه اجرایی v1.0)
## پیاده‌سازی‌شده روی زیرساخت OpenClaw + Hermes — پروژه AntiGravity
**تاریخ:** ۸ اکتبر ۲۰۲۶ · **Owner:** محدثه (دانش) + پیمان (کیفیت)

هر SOP: هدف، ابزار اجرایی واقعی، مسیر فایل، خروجی، معیار.

---

## گروه A — ورود و فروش (اولویت: بسیار بالا — فاز ۰ و ۱)

### SOP-01: دریافت و صلاحیت‌سنجی سرنخ
- **هدف:** تعیین وضعیت هر سرنخ ظرف ۱۵ دقیقه، دقت ≥ ۸۵٪
- **ابزار اجرایی:** Skill `lead-qualify` (`.agents/skills/lead-qualify/SKILL.md` در پروژه AntiGravity) + اتوماسیون `xstudio-lead-intake` (OpenClaw watcher)
- **ورودی:** `x-studio-os/inbox/leads/*.json` (فرم وب، واتساپ، تلگرام، ایمیل)
- **خروجی:** `x-studio-os/crm/leads.json` + پیام مناسب از طریق کانال OpenClaw + اعلان به مسئول فروش
- **Decision:** accepted → پروژه موقت + Discovery ظرف ۴۸ ساعت | need_more_info → درخواست اطلاعات | rejected → پیام رد محترمانه + آرشیو

### SOP-02: اجرای Discovery Session
- **هدف:** درک دقیق نیاز، اهداف و محدودیت‌ها
- **ابزار:** قالب `x-studio-os/templates/discovery-checklist.md` + ثبت در `x-studio-os/inbox/discovery/`
- **چک‌لیست:** هدف اصلی، مخاطب، تعریف موفقیت، بودجه/زمان، نمونه‌های محبوب/ممنوعه
- **خروجی:** خلاصه Discovery ظرف ۲۴ ساعت → ورودی SOP-04

### SOP-03: تولید و ارسال Proposal
- **هدف:** پیشنهاد حرفه‌ای ظرف حداکثر ۴۸ ساعت پس از Discovery
- **ابزار:** قالب `x-studio-os/templates/proposal-template.md` + Pricing Matrix
- **پیگیری خودکار:** اتوماسیون `xstudio-proposal-followup` (روزانه ۱۰ صبح — Proposalهای ۴۸h بی‌پاسخ)

## گروه B — اجرا و تولید (اولویت: بالا — فاز ۱)

### SOP-04: تولید Brief استاندارد
- **ابزار:** Skill `brief-generator` + اتوماسیون `xstudio-lead-to-brief`
- **خروجی:** Brief ۸ بخشی در `x-studio-os/projects/<id>/brief.md`
- **معیار:** ≤ ۸۰۰ کلمه، معیار موفقیت قابل اندازه‌گیری، تأیید انسانی پیمان

### SOP-05: Brand Audit
- **هدف:** درک وضعیت برند و شکاف‌ها
- **ابزار:** Skill `strategy-analysis` (حالت audit) + جمع‌آوری دارایی‌ها
- **خروجی:** گزارش Audit در `x-studio-os/projects/<id>/brand-audit.md`

### SOP-06: تولید Concept و ارزیابی
- **ابزار:** Skill `strategy-analysis` → Skill `concept-generator` → Skill `qa-checker`
- **جریان:** ۳–۵ کانسپت → امتیاز خودکار → انتخاب انسانی (اجباری) → توسعه منتخب
- **خروجی:** `x-studio-os/projects/<id>/concepts.md`

### SOP-07: تولید تصویر با AI (چندمدلی)
- **قوانین:** پرامپت نسخه‌بندی‌شده از `x-studio-os/prompts/`، حداقل ۲ مدل برای تنوع، QA اجباری
- **ابزار:** تولید تصویر از طریق skillهای موجود پروژه (banner-design, design) + prompt-reverse

### SOP-08: تولید ویدیو / تیزر
- **جریان:** Storyboard → تولید → تدوین → QA → تحویل
- **ابزار:** skillهای video پروژه + kanban-video-orchestrator برای pipeline چندایجنته

### SOP-09: QA چهارلایه
- **ابزار:** Skill `qa-checker` + بازبینی انسانی
- **لایه‌ها:** فنی ۲۵٪ + خلاق ۳۰٪ + برند ۲۵٪ + کسب‌وکار ۲۰٪
- **معیار:** حداقل ۸۰ — زیر ۸۰ = توقف تحویل + revise

### SOP-10: تحویل و دریافت بازخورد
- **جریان:** بسته‌بندی → ارسال + توضیح → فرم بازخورد استاندارد → ثبت در Knowledge Core
- **خروجی:** بازخورد ساختاریافته در `x-studio-os/knowledge/<project-id>/feedback.md`

## گروه C — دانش و سیستم (اولویت: متوسط — فاز ۱ و ۲)

### SOP-11: ثبت Knowledge Package (اجباری — ۱۰۰٪ پروژه‌ها)
- **ابزار:** Skill `knowledge-capture` + اتوماسیون `xstudio-knowledge-capture`
- **Trigger:** وضعیت پروژه → Completed
- **خروجی:** `x-studio-os/knowledge/<project-id>/knowledge-package.md`

### SOP-12: به‌روزرسانی کتابخانه پرامپت
- **فرکانس:** هفتگی / پس از هر پروژه مهم
- **قانون:** هر پرامپت نسخه مدل داشته باشد (metadata: model, version, KPI, date)
- **مسیر:** `x-studio-os/prompts/`

### SOP-13: Benchmark ماهانه مدل‌ها
- **ابزار:** اتوماسیون `xstudio-model-benchmark` (اول هر ماه) + اسکریپت `scripts/run-benchmark.py`
- **۳ task استاندارد:** استراتژی، خلاقیت، تولید — روی Nemotron، Claude (1xai)، Hermes محلی
- **خروجی:** `benchmarks/YYYY-MM-benchmark.md` + به‌روزرسانی runtime-router.yaml

### SOP-14: مدیریت Skillهای OpenClaw
- **قانون:** هیچ Skill بدون تست و مستند وارد محیط اصلی نشود
- **جریان:** ساخت در workshop-skills → تست → انتقال به `.agents/skills/` پروژه
- **نسخه‌بندی:** frontmatter version در هر SKILL.md

### SOP-15: بکاپ و نسخه‌بندی Knowledge Core
- **فرکانس:** روزانه خودکار (git) + هفتگی دستی
- **ابزار:** git commit خودکار پوشه `x-studio-os/` + اتوماسیون `xstudio-knowledge-backup` (هفتگی)

## گروه D — مشتری و رشد (فاز ۲ به بعد)

### SOP-16: گزارش ماهانه Retainer
- **محتوا:** کارهای انجام‌شده + نتایج + پیشنهاد ماه بعد
- **ابزار:** اتوماسیون `xstudio-retainer-report` (اول هر ماه) — جمع‌آوری از crm + knowledge

### SOP-17: شناسایی فرصت Upsell
- **زمان:** پس از تحویل موفق یا در گزارش ماهانه
- **خروجی:** فرصت‌های upsell در crm

### SOP-18: مدیریت درخواست تغییر (Change Request)
- **قانون:** هر تغییر خارج از Scope باید برآورد و تأیید جداگانه داشته باشد
- **ثبت:** `x-studio-os/crm/change-requests.json`

### SOP-19: بستن پروژه و درس‌آموزخته
- **خروجی:** Knowledge Package + بازخورد داخلی + بستن پروژه در crm

### SOP-20: آنبوردینگ مشتری جدید Workforce
- **جریان:** معرفی سیستم + دسترسی‌ها + تقویم محتوا + نقاط تماس
- **خروجی:** بسته آنبوردینگ در `x-studio-os/templates/onboarding-pack.md`

---

## جمع‌بندی اولویت پیاده‌سازی

| اولویت | SOP | وضعیت اتوماسیون در این ریپو |
|--------|-----|------------------------------|
| بسیار بالا | 01, 02, 03, 04, 09, 11 | skillها ساخته شد + ۴ اتوماسیون OpenClaw فعال |
| بالا | 05, 06, 07, 10, 12 | skillها ساخته شد + قالب‌ها |
| متوسط | 08, 13, 14, 16, 19, 20 | benchmark + backup اتوماسیون فعال |
| پایین‌تر | 15, 17, 18 | دستی — فاز ۲ |

---
*X Studio · Deep SOPs v1.0 · AntiGravity implementation*
