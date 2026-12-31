# collage-reel: ريل الكولاج

<div dir="rtl">

مهارة لـ Claude Code تصنع ريل عمودياً (1080×1920) بأسلوب ريل عمّان: إطار استوديو المونتاج بروح الصحيفة والكولاج، صور مقصوصة تتركّب قطعةً قطعة، تدرّج لوني دافئ، وبطاقات عربية ممزّقة. تكتب موضوعاً واحداً (بلداً أو مدينة أو شخصاً أو موضوعاً تاريخياً)، فيجلب Claude النص والصور المرخّصة ويبني الريل. كل شيء يُرسم بالكود (Python و ffmpeg)، دون أي نموذج فيديو أو صور.

صاحب المهارة: المستقبل الرقمي، على GitHub باسم Abdaljaleel36.

الإصدار 1.1، 31 ديسمبر 2026: لا سطر اعتمادات على الشاشة، والاعتماد يُلصق في وصف المنشور.

## معاينة

إطارات من ريل عمّان الذي بنته هذه المهارة، باللوحة الزمردية والذهبية على ورق كريمي:

<p align="center">
  <img src="docs/frame-opener.jpg" width="270" alt="الافتتاحية">
  <img src="docs/frame-theatre.jpg" width="270" alt="المسرح الروماني">
  <img src="docs/frame-citadel.jpg" width="270" alt="القلعة">
</p>

[شاهد المقطع (62 ثانية، 540×960)](docs/preview.mp4) — الريل نفسه مبني بالكود، والصور من ويكيميديا كومنز برخصها المذكورة في اعتمادات كل تشغيل.

## التثبيت

انسخ مجلد `collage-reel` إلى `~/.claude/skills/`، ثم:

</div>

```bash
cd ~/.claude/skills/collage-reel
python3 -m pip install -r requirements.txt
python3 scripts/fetch_fonts.py
python3 scripts/doctor.py
```

<div dir="rtl">

إذا رفض pip التثبيت على النظام، فأنشئ بيئة افتراضية (`python3 -m venv ~/.venvs/collage-reel`) وشغّل كل السكربتات بها.

ثم قل لـ Claude Code مثلاً: «ريل كولاج عن عمّان».

## التثبيت في تطبيق Claude (جوال أو متصفح)

المهارة تعمل في تطبيق Claude كما تعمل في Claude Code.

1. اضغط مجلد `collage-reel` في ملف ZIP، بحيث يكون المجلد نفسه في أعلى الأرشيف لا الملفات وحدها.
2. من claude.ai: **Customize ← Skills ← ‎+‎ ← Upload a skill**، وارفع الملف. إن كان الشريط الجانبي يعرض **Plugins** فالطريق **Plugins ← Add ← Upload plugin**.
3. قبل الرفع شغّل **Settings ← Capabilities ← Create and edit files** (في الواجهة الجديدة «Code execution and file creation»)، ومعه **Use the internet while making files**، لأن المهارة تجلب الخطوط والنص والصور.
4. **الخطط المدفوعة (Pro وما فوق):** أضف المواقع الخمسة من **Settings ← Capabilities ← Allowed websites ← Manage**، وإلا توقّف جلب النص والصور:
   `wikidata.org` · `ar.wikipedia.org` · `ar.wikisource.org` · `commons.wikimedia.org` · `upload.wikimedia.org`

   الحقل يقبل النطاق وحده، دون `https://` ودون مسار. الأول للتحقّق من الموضوع، والثاني للنص، والثالث للشعر، والرابع لصفحات الصور ورخصها، والخامس لملفات الصور نفسها.
5. **الخطة المجانية:** لا توجد قائمة مواقع مسموحة تُعدَّل، فالطريق أن تلصق في المحادثة الصور والنص أو المصادر التي تريد العمل منها، وتبني المهارة من المرفقات وحدها دون أي إعداد. الجودة تعتمد على ما تلصقه.
6. بعد التثبيت اكتب «/» واختر `collage-reel`، أو قل «اعمل لي ريل كولاج عن …». في أول تشغيل اطلب «شغّل doctor» ليتأكد من ffmpeg والمكتبات.

### الصوت: الفيديو يخرج بلا كلام

المهارة لا تصنع صوتاً بشرياً: لا تحويل نصّ إلى كلام، ولا تقليد صوت. الريل يخرج بلا تعليق صوتي، ومعه موسيقى مركّبة فقط، والكلمات على الشاشة.

الصوت صوتك أنت: سجّل التعليق وأضفه، أو وصّل ElevenLabs في حسابك ليُولَّد التعليق ويُركَّب على الملف. وإن لم يكن أيٌّ منهما، أرسل الملف إلى من يسجّل التعليق ليضيفه بعدها. لا تنتظر صوتاً في الملف من نفسه.


## ما يجب تثبيته

| المطلوب | التفاصيل |
| --- | --- |
| Claude Code | هو الذي يقرأ المهارة ويتّخذ قرارات الاختيار والقص والتوزيع. |
| Python 3.9 أو أحدث | جُرّب على 3.12 فقط. |
| مكتبات Python | Pillow (مع libraqm لتشكيل العربية) و NumPy و OpenCV و SciPy. |
| ffmpeg و ffprobe | مع مُرمِّز libx264. جُرّب على 6.1.1. |
| الخطوط | Lalezar و Aref Ruqaa و Alexandria (رخصة SIL OFL). يحمّلها `fetch_fonts.py` من مستودع Google Fonts. |
| الإنترنت | لجلب الخطوط والنص والصور. |
| Node.js | **المهارة لا تحتاجه.** قد يحتاجه تثبيت Claude Code نفسه بحسب طريقة التثبيت. |

جُرّبت على Linux فقط.

## قواعد الدقّة

1. كل معلومة وتاريخ واسم ورقم واقتباس من مصدر قُرئ فعلاً وحُفظ. الذاكرة ومقتطفات البحث ليست مصادر.
2. المصدر مسجّل بجانب العبارة في `out/SOURCES.txt`.
3. الشعر يُنقل حرفياً مع تسمية مصدره.
4. ما بين «…» مطابق كلمةً كلمةً لما في المصدر.
5. الصورة هي الموضوع الموثّق، مع صاحبها ورخصتها ومصدرها.
6. لا تُختلق ولا تُولَّد صورة أو بيت أو معلومة أو اسم أو رخصة.
7. ما لا يمكن التحقّق منه يظهر عليه «غير موثّق» ويُسرد في SOURCES.
8. Claude يفحص ما لا يفحصه الكود: أن الاقتباس يسند الجملة فعلاً.
9. إذا اختلفت المصادر قيل ذلك.

## لوحات الألوان

`classic` (كريمي وبرتقالي محروق)، `ink-amber` (حبري وكهرماني)، `copper-olive` (نحاسي وزيتوني)، `sepia` (بنّي محايد)، و`teal-studio` وهو شكل ريل عمّان الأول. تتغيّر الألوان وحدها، لا التخطيط.

## ما يُجلب وقت التشغيل

الموضوع من Wikidata، والخلفية من ويكيبيديا، والشعر من ويكي مصدر، والمصادر من العناوين التي تُقرأ، والصور من ويكيميديا كومنز (و Openverse عند الطلب)، والخطوط من Google Fonts. الحزمة لا تحوي صورة أو صوتاً أو موسيقى أو مقطعاً أو خطاً.

## الاعتمادات والمصادر

كل تشغيل يكتب `out/CREDITS.txt` (ما ظهر فعلاً، مع نصّ جاهز لوصف المنشور) و `out/SOURCES.txt`، مع نسخ مؤرّخة.

لا يُكتب أي سطر اعتمادات على الشاشة: الإطار يحمل اسم الصفحة وسطرها التعريفي فقط. الاعتماد يتم بالسطر الجاهز في `out/CREDITS.txt`، يُلصق كما هو في وصف المنشور، وفيه صاحب كل صورة ورخصتها والموسيقى و ShareAlike إن وُجد.

## ما ترفضه المهارة

- رخص NC و ND، وأي صورة بلا صاحب أو رخصة أو مصدر، أو لم يُنظر إليها ويُسجَّل قبولها.
- قصيدة غير ثابتة في الملك العام، إلا بإذن يذكره المستخدم.
- اقتباساً ليس في مصدره، أو بيتاً غُيّر، أو بطاقة فيها كلمات ليست في النص.
- الصوت الاصطناعي أو المقلَّد. الصوت صوتك، أو لا صوت.
- لا تسجيل لصوت بشري: الملف يخرج بلا كلام، ومعه موسيقى مركّبة فقط. التعليق الصوتي يُضاف بعدها خارج المهارة.
- النشر دون موافقتك.

## ما لا تفعله

- لا تحكم على صحّة المصدر نفسه، ولا تضمن الرخصة المكتوبة على الموقع.
- لا تستمع إلى الصوت؛ يُفحص المستوى والتوقيت فقط، فاستمع أنت قبل النشر.
- القص آليّ بطرق تقليدية، يفشل أحياناً ويحتاج ضبطاً أو رسم حدود.
- مقاس واحد (9:16). العربية وحدها هي المجرَّبة.

## ما احتاج إلى إنسان في ريل عمّان

- **النص** كتبه أو اعتمده صاحب العمل، و**الصوت** جاء تسجيلات جاهزة، و**الصور** جُمعت مسبقاً مع رخصها.
- **الحكم على الذوق:** النسخة الأولى رفضها صاحب العمل (صور صغيرة بلا حياة)، وأُعيد بناؤها ثم اعتمدها.
- **إحداثيات القص ومحو الأشخاص وتوزيع المشاهد الـ27** قرّرها Claude بالنظر إلى الصور. ليست آلية.
- أداة `plan.py` لم يُصنع بها ريل عمّان. توقّع أن تحتاج مسودتها تعديلاً.

## ما جُرّب

هذه الحزمة أُعيد بناؤها من المصادر الباقية؛ التفاصيل في القسم الإنجليزي. لم تُقارن بالفيديو المعتمد.

## التراخيص

الكود والتوثيق ونص المثال برخصة MIT. الاقتباسات القصيرة من ويكيبيديا داخل مجلد المثال تحت رخصة CC BY-SA 4.0، ومصدرها وترخيصها في ملف الفهارس هناك. الخطوط لها رخصة OFL. الصور ليست ضمن الحزمة، ورخصها في ملف الاعتمادات. تخطيط الإطار مستوحى من ريل لصانع محتوى آخر (مير العراقي، «عبر العراق») دون نسخ أي مادة منه.

</div>

---

# English

A Claude Code skill that makes a 9:16 (1080×1920) reel in the style of the Amman reel: a newspaper-and-collage editing-studio frame, cut-outs assembling piece by piece, a warm grade and torn Arabic cards. You give one topic (a country, city, person or short historical subject); Claude fetches the text and licensed pictures and builds the reel. Everything is drawn by code (Python and ffmpeg). No video or image model is used.

Author: المستقبل الرقمي, GitHub `Abdaljaleel36`.

Version 1.1, 31 December 2026: no attribution line on screen; the credits go in the post caption.

## Preview

Frames from the Amman reel this skill built, in the emerald and gold palette on cream paper:

<p align="center">
  <img src="docs/frame-opener.jpg" width="270" alt="opener">
  <img src="docs/frame-theatre.jpg" width="270" alt="Roman theatre">
  <img src="docs/frame-citadel.jpg" width="270" alt="the Citadel">
</p>

[Watch the clip (62 s, 540x960)](docs/preview.mp4). The reel is drawn entirely by code; the pictures are Wikimedia Commons files under their own licences, credited per run.

## Install

Copy the `collage-reel` folder to `~/.claude/skills/` and run the four commands above (in a virtual environment if pip refuses a system install). Then ask, for example: "make a collage reel about Amman".

## Install in the Claude app (phone or browser)

The skill runs in the Claude app as well as in Claude Code.

1. Zip the `collage-reel` folder so the folder itself is at the top of the archive, not the files on their own.
2. On claude.ai: **Customize → Skills → + → Upload a skill** and upload the ZIP. If the sidebar shows **Plugins**, use **Plugins → Add → Upload plugin**.
3. First turn on **Settings → Capabilities → Create and edit files** (in the newer layout "Code execution and file creation"), and with it **Use the internet while making files**, because the skill fetches fonts, text and pictures.
4. **Paid plans (Pro and above):** add the five sites under **Settings → Capabilities → Allowed websites → Manage**, or fetching text and pictures stops:
   `wikidata.org` · `ar.wikipedia.org` · `ar.wikisource.org` · `commons.wikimedia.org` · `upload.wikimedia.org`

   The field takes the domain alone, with no `https://` and no path. The first resolves the subject, the second gives the text, the third the poetry, the fourth the picture pages and their licences, the fifth the picture files themselves.
5. **Free plan:** there is no allowed-sites list to edit, so paste the pictures and the text or sources you want into the chat, and the skill builds from those attachments alone with no setting. Quality depends on what you paste.
6. After installing, type "/" and pick `collage-reel`, or just say "make a collage reel about …". On the first run, ask it to run doctor to confirm ffmpeg and the packages.

### Sound: the video comes out silent

The skill makes no human voice: no text-to-speech, no imitation. The reel comes out with no voiceover, carrying only the synthesised bed, with the words on screen.

The voice is yours to add: record the narration and put it in, or connect ElevenLabs to your account so the narration is generated and mixed in. If neither, send the file to whoever records the voiceover and they add it afterwards. Do not expect speech inside the file.

## You need

| What | Notes |
| --- | --- |
| Claude Code | It reads the skill and makes the choosing, cutting and layout decisions. |
| Python 3.9+ | Tested on 3.12 only. |
| Python packages | Pillow (with libraqm for Arabic shaping), NumPy, OpenCV, SciPy. Tested with Pillow 13.0, NumPy 2.6, OpenCV 5.1, SciPy 1.18. |
| ffmpeg and ffprobe | With libx264. Tested with 6.1.1. |
| Fonts | Lalezar, Aref Ruqaa, Alexandria (SIL OFL), downloaded by `fetch_fonts.py`. |
| Internet | For fonts, text and pictures. |
| Node.js | **Not needed by the skill.** Your way of installing Claude Code may need it. |

Tested on Linux only.

## Accuracy rules

1. Every fact, date, name, number and quotation comes from a source that was read and saved. Memory and search snippets are not sources.
2. The source is recorded next to the statement in `out/SOURCES.txt`.
3. Verse is quoted exactly, with its source.
4. «…» is word for word.
5. A picture is the documented subject, with author, licence and source.
6. Nothing is invented or generated: no picture, verse, fact, name or licence.
7. What cannot be verified is tagged «غير موثّق» on screen and listed.
8. Claude checks what code cannot: that the quote really supports the sentence.
9. Disagreement between sources is said, not hidden.

The full wording is in `collage-reel/SKILL.md`.

## Palettes

`classic`, `ink-amber`, `copper-olive`, `sepia`, and `teal-studio` (the first Amman look). A palette changes colour only, never the layout.

## What is fetched at run time

Subject from Wikidata, background from Wikipedia, verse from Arabic Wikisource, sources from the pages you read, pictures from Wikimedia Commons (Openverse on request), fonts from Google Fonts. The package holds no picture, voice, music, clip or font file.

## Credits and sources

Each run writes `out/CREDITS.txt` (what is actually shown, with a caption block) and `out/SOURCES.txt`, plus dated copies.

Nothing on screen carries attribution: the frame shows the page name and tagline only. The caption block in `out/CREDITS.txt` is what satisfies CC BY, and it is pasted into the post as it stands, naming each photographer, licence, the music, and ShareAlike when it applies.

## What it refuses

- NC and ND licences; a picture without author, licence and source, or without a recorded `keep` verdict.
- A poem not established as public domain, unless you state you have permission.
- A quote missing from its source, altered verse, a card with words the text does not have.
- Synthetic or imitated voice. The voice is yours, or there is none.
- No spoken narration at all: the file comes out with no speech, only the synthesised bed. A voiceover is added afterwards, outside the skill.
- Publishing without your OK.

## What it does NOT do

- It does not judge whether a source is right, or guarantee a licence stated on a website.
- Claude cannot listen: audio is checked by level and timing. Listen before publishing.
- Cut-outs use classical OpenCV methods; some photos need tuning or a traced polygon.
- One format (9:16). Only Arabic has been tried.

## Where the Amman reel needed a human

The script was written or approved by the owner; the voice arrived as finished recordings; the photos were collected with their licences beforehand. The owner rejected the first cut (small, lifeless pictures) and approved the rebuild. Cut shapes, people removal and the 27 scene layouts were decided by Claude looking at the pictures; they are not automatic. `plan.py` was not used for the Amman reel.

## What was tested

This package was rebuilt from surviving source material. On Linux:

- `doctor.py`: no MISSING.
- Fetching: topic (عمّان), a public-domain poem copied from Wikisource, a Wikipedia source saved, a sourced line accepted and a wrong quote refused, pictures found on Commons.
- A short new project ran `build.py` end to end, without a voice and with a test tone as voice.
- The example: files downloaded, `check.py` passed with no errors (six "unverified" warnings), and the full 64.27 s silent video rendered.
- **Not done:** no comparison with the approved video, whose final layouts did not survive; no real voice recording; the `--openverse` search was never completed (its daily anonymous limit was used up); `--refetch`, palette mixing and `poly` cuts ran but their output was not inspected; no second machine; nobody has listened to the music.

## Licences

Code, documentation and the example text: MIT. The short Wikipedia sentences quoted by the example are CC BY-SA 4.0, listed with their article and licence in the example's source index. Fonts: their own OFL. No pictures are included; their licences are listed per run. The frame layout was inspired by another creator's reel (مير العراقي, «عبر العراق»); none of its material is copied.
