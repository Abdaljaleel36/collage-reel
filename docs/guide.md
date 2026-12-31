# دليل الاستخدام: ريل كولاج

<div dir="rtl">

هذا الدليل لمن ثبّت المهارة ويريد أن يخرج بريل كامل. الخطوات مرتّبة كما تحتاجها فعلاً.

## ١. التثبيت في تطبيق Claude

1. حمّل مجلد `collage-reel` واضغطه في ملف ZIP، بحيث يكون المجلد نفسه في أعلى الأرشيف.
2. من claude.ai: **Customize ← Skills ← ‎+‎ ← Upload a skill**، وارفع الملف. وإن كان الشريط الجانبي يعرض **Plugins** فالطريق **Plugins ← Add ← Upload plugin**.
3. شغّل **Settings ← Capabilities ← Create and edit files**، ومعه **Use the internet while making files**.

## ٢. المواقع المسموحة (الخطط المدفوعة)

من **Settings ← Capabilities ← Allowed websites ← Manage** أضف:

`*.wikidata.org` · `*.wikipedia.org` · `*.wikisource.org` · `*.wikimedia.org` · `api.openverse.org` · `cdn.freesound.org` · `elevenlabsusercontent.com` · `storage.googleapis.com`

الحقل يقبل النطاق وحده. الأربعة الأولى للموضوع والنص والشعر والصور، والخامس والسادس لمصدرَي الصور والأصوات، والأخيران لتنزيل الصوت المولَّد.

## ٣. أول تشغيل

اكتب «/» واختر `collage-reel`، أو قل «اعمل لي ريل كولاج عن إربد». أول مرة اطلب «شغّل doctor» ليتأكد من ffmpeg والمكتبات.

المهارة تسألك أول ما تبدأ ثلاثة أسئلة في رسالة واحدة، ولكل منها اقتراح تجاوب عليه بكلمة: اللوحة اللونية (المقترح `classic`، و`teal-studio` لشكل ريل عمّان)، ونص التذييل (اسم الصفحة والسطر التعريفي)، والصوت (تعليقك أو ElevenLabs أو صامت). بعدها ما تسألك إلا نوع النص إن لم تحدده (قصيدة، تعليق وثائقي، أم معلومات)، والمعنى المقصود إن كان الاسم ملتبساً.

## ٤. الصوت: سؤال واحد وطريقان

هذا ثالث الأسئلة الثلاثة في البداية: إن جاوبت عليه هناك ما بينسأل مرة ثانية، وإن تركته مفتوحاً تسألك مرة واحدة قبل البناء: «عندك تعليق جاهز ولا بدك تربط إليفن لابس؟»

### الطريق الأول: عندك تعليق جاهز

سجّل التعليق بأي مسجّل، سطراً لكل ملف أو ملفاً واحداً. ضع الملفات في مجلد `voice` داخل المشروع وقل للمهارة أين هي. تركّبها على السطور وتعيد ضبط التوقيت على طول الصوت الحقيقي، فتتبع الصورة الصوت.

### الطريق الثاني: تربط ElevenLabs

1. أنشئ حساباً مجانياً على elevenlabs.io.
2. في Claude: **Plugins ← Add** واختر موصل ElevenLabs، ثم **Connect** وسجّل الدخول بحسابك. مرة واحدة فقط.
3. قل للمهارة إنك تريد التعليق منها. تختار الصوت الجاهز المناسب لمزاج الريل، تولّد سطراً سطراً، تركّب الصوت على الصورة، وتذكر اسم الصوت في التقرير وفي ملف الاعتمادات.

الحساب المجاني يعطي رصيداً شهرياً يكفي عدة ريلز قصيرة (الريل دقيقة تقريباً، أي بضع مئات من الحروف). التوليد يستهلك من رصيدك، ولا تُولَّد السطور مرتين.

### لا هذا ولا ذاك

يخرج الريل صامتاً بموسيقى مركّبة فقط، والكلمات على الشاشة، ويُقال ذلك في التقرير. أرسل الملف لمن يسجّل التعليق ليضيفه بعدها.

## ٥. ما يخرج من كل تشغيل

- `out/reel.mp4` الفيديو.
- `out/CREDITS.txt` ما ظهر فعلاً: أصحاب الصور ورخصها، الموسيقى، الصوت المستخدم، ونصّ جاهز للصق في وصف المنشور. لا يُكتب أي سطر اعتمادات على الشاشة، فالوصف هو مكان الاعتماد.
- `out/NARRATION.txt` نصّ التعليق كاملاً، بلا عناوين، جاهز للنسخ وإعادة الاستخدام.
- `out/NARRATION.srt` ترجمة كل سطر بتوقيته الحقيقي، تُستخدم في المنشورات والترجمة.
- `out/SOURCES.txt` كل معلومة ومصدرها، وما لم يُتحقّق منه.

## ٦. إن تعطّل شيء

- **الملف بلا صوت:** لا تربط ElevenLabs، أو التوليد لم يحدث. اطلب من المهارة توليد التعليق أو ضع تسجيلك.
- **فشل جلب النص أو الصور:** موقع مسموح ناقص. أضف النطاق ثم أعد المحاولة.
- **doctor يقول MISSING:** مكتبة ناقصة أو ffmpeg. ثبّتها ثم أعد التشغيل.
- **الخط العربي مقطّع:** Pillow بلا libraqm. ثبّت نسخة معها.

## ٧. ما لا تفعله المهارة

لا تختلق صورة، ولا بيتاً، ولا رقماً، ولا رخصة. ما لا يُتحقّق منه يظهر عليه «غير موثّق» ويُسرد في SOURCES. ولا تنشر شيئاً دون موافقتك.

</div>

---

# User guide: Collage Reel

For anyone who installed the skill and wants a finished reel. The steps are in the order you need them.

## 1. Install in the Claude app

1. Zip the `collage-reel` folder so the folder itself sits at the top of the archive.
2. On claude.ai: **Customize → Skills → + → Upload a skill**, and upload the ZIP. If the sidebar shows **Plugins**, use **Plugins → Add → Upload plugin**.
3. Turn on **Settings → Capabilities → Create and edit files**, and with it **Use the internet while making files**.

## 2. Allowed websites (paid plans)

Under **Settings → Capabilities → Allowed websites → Manage** add:

`*.wikidata.org` · `*.wikipedia.org` · `*.wikisource.org` · `*.wikimedia.org` · `api.openverse.org` · `cdn.freesound.org` · `elevenlabsusercontent.com` · `storage.googleapis.com`

The field takes the domain alone. The first four cover the subject, the text, the poetry and the pictures; the next two the picture and sound sources; the last two the download of generated audio.

## 3. First run

Type "/" and pick `collage-reel`, or just say "make a collage reel about Irbid". On the first run ask it to run doctor, which checks ffmpeg and the packages.

The skill opens with three questions in one message, each with a suggestion you can answer with one word: the palette (`classic` by default, `teal-studio` for the Amman look), the footer text (page name and tagline), and the sound (your recording, ElevenLabs, or silent). After that it asks only the kind of text if you did not say (poem, documentary narration, or plain information), and which meaning you want if the name is ambiguous.

## 4. Sound: one question, two paths

That is the third of the three opening questions: answered there, it is never asked again; left open, it asks once before building: "do you have a ready recording, or do you want to connect ElevenLabs?"

### Path one: you have a recording

Record the narration in any recorder, one file per line or one file for all. Put the files in the project's `voice` folder and tell the skill where they are. It places them on the lines and re-times the reel to the real audio, so the picture follows the voice.

### Path two: connect ElevenLabs

1. Make a free account at elevenlabs.io.
2. In Claude: **Plugins → Add**, choose the ElevenLabs connector, then **Connect** and sign in with your account. Once.
3. Tell the skill you want the narration from it. It picks the stock voice that fits the reel's mood, generates line by line, mixes the narration in, and names the voice in the report and in the credits file.

A free account gives a monthly credit allowance that covers several short reels (a reel is about a minute, a few hundred characters). Generation spends your credits, and lines are never generated twice.

### Neither

The reel goes out silent with the synthesised bed only, the words on screen, and the skill says so in the report. Send the file to whoever records the voiceover.

## 5. What each run produces

- `out/reel.mp4` the video.
- `out/CREDITS.txt` what was actually shown: picture authors and licences, the music, the voice used, and a block ready to paste into the post caption. Nothing is drawn on screen, so the caption is where attribution lives.
- `out/NARRATION.txt` the narration text in full, no headers, ready to copy and reuse.
- `out/NARRATION.srt` every line with its real timings, for subtitles and captions.
- `out/SOURCES.txt` every fact with its source, and what could not be verified.

## 6. When something breaks

- **No sound in the file:** ElevenLabs is not connected, or nothing was generated. Ask the skill to generate the narration, or add your own recording.
- **Fetching text or pictures fails:** an allowed website is missing. Add the domain and run again.
- **doctor reports MISSING:** a package or ffmpeg is missing. Install it and rerun.
- **Arabic letters come out broken:** Pillow without libraqm. Install a build that has it.

## 7. What the skill will not do

It will not invent a picture, a line of poetry, a number or a licence. Anything it cannot verify is marked «غير موثّق» on screen and listed in SOURCES. And it publishes nothing without your OK.
