"""Persian (Farsi) translations of the documentation pages.

Each constant mirrors the English body in ``docs_pages_a/b/c.py`` exactly:
same order, same ``id`` anchors, same code samples, same API signatures.
Only prose, headings and table labels are translated — identifiers, code and
numbers stay verbatim, because those are what a reader copies.

The English files remain the single source of truth for structure; this file
is checked against them by ``scripts/check_docs.py``.
"""

from __future__ import annotations

# ----------------------------------------------------------------------
# 1. overview
# ----------------------------------------------------------------------
OVERVIEW_FA = """
<section class="hero">
<h1>تمام بخش‌های «بله»، در یک کلاینت async.</h1>
<p class="lead">
  <strong>bale xyz</strong> یک کلاینت کامل پایتون برای پیام‌رسان «بله» است:
  نشست کاربری، توکن ربات، تماس تصویری و دسترسی تایپ‌شده به تمام
  <strong>۶۸۳ RPC داخلی</strong> — که در زمان ایمپورت و از روی پروتکل وب
  رسمی بازسازی می‌شود، بدون هیچ کد تولیدشده‌ای برای نگهداری.
</p>

<div class="badges">
  <span class="badge ok">۶۸۳ RPC تایپ‌شده</span>
  <span class="badge ok">۳۰ از ۳۰ متد میت</span>
  <span class="badge info">پایتون ۳.۱۰ به بالا</span>
  <span class="badge">MIT</span>
  <span class="badge">بدون تولید کد</span>
</div>

<div class="btn-row">
  <a class="btn btn-primary" href="install.html">همین حالا نصب کنید ←</a>
  <a class="btn btn-ghost" href="quickstart.html">شروع سریع</a>
  <a class="btn btn-ghost" href="conferences.html">کنفرانس صوتی</a>
</div>
</section>

<div class="stats">
  <div class="stat"><b>683</b><span>متد RPC</span></div>
  <div class="stat"><b>52</b><span>سرویس</span></div>
  <div class="stat"><b>5,520</b><span>فیلد تایپ‌شده</span></div>
  <div class="stat"><b>30</b><span>تماس میت</span></div>
  <div class="stat"><b>73</b><span>تست</span></div>
</div>

<h2 id="why">چرا این کتابخانه</h2>

<p>
  بیشتر کلاینت‌های «بله» یا در Bot API متوقف می‌شوند یا چند endpoint خاص را
  هاردکد می‌کنند. bale xyz مسیر سوم را می‌رود: توصیف <em>کامل</em> پروتکل را از
  باندل وب عمومی بازسازی می‌کند و بعد در زمان اجرا پیام‌های واقعی protobuf
  می‌سازد. یعنی هر RPC — حتی متدهای ناشناخته‌ای مثل
  <code>bale.kifpool.v1.Kifpool</code> — یک درخواست تایپ‌شدهٔ درست تولید می‌کند،
  و انتشار جدید «بله» فقط به ساخت دوبارهٔ یک فایل ایندکس نیاز دارد.
</p>

<div class="grid grid-2">
  <a class="card" href="conferences.html">
    <span class="icon" aria-hidden="true">▤</span>
    <h3>کنفرانس صوتی‌محور</h3>
    <p>هر ۳۰ متد <code>bale.meet.v1.Meet</code> پوشش داده شده، با پیلودهایی که بایت‌به‌بایت با یک کپچر واقعی مرورگر راستی‌آزمایی شده‌اند.</p>
  </a>
  <a class="card" href="auth.html">
    <span class="icon" aria-hidden="true">◈</span>
    <h3>سه راه برای احراز هویت</h3>
    <p>شماره تلفن + کد پیامک، رشتهٔ <code>user_id:jwt</code> خروجی‌گرفته‌شده، یا استخراج نشست مستقیماً از مرورگر محلی.</p>
  </a>
  <a class="card" href="bots.html">
    <span class="icon" aria-hidden="true">◇</span>
    <h3>ربات و کاربر، یک API</h3>
    <p>کافی است توکن ربات بدهید تا همان <code>Client</code> با Bot API سبک تلگرام حرف بزند. نشست‌ها و ربات‌ها کنار هم کار می‌کنند.</p>
  </a>
  <a class="card" href="raw-rpc.html">
    <span class="icon" aria-hidden="true">✦</span>
    <h3>هیچ چیزی دور از دست نیست</h3>
    <p>هر RPC که wrapper راحتی ندارد، فقط یک <code>client.call(...)</code> فاصله دارد و کدگذاری تایپ‌شده‌اش بر عهدهٔ شماست.</p>
  </a>
</div>

<h2 id="architecture">چطور کنار هم کار می‌کنند</h2>

<p>پنج لایه، که هر کدام به‌تنهایی قابل استفاده‌اند:</p>

<div class="table-wrap">
<table>
<thead><tr><th>لایه</th><th>چه چیزی به شما می‌دهد</th><th>ماژول</th></tr></thead>
<tbody>
<tr><td><strong>پروتکل</strong></td><td>۶۸۳ نوع درخواست + ۶۸۳ نوع پاسخ protobuf، ساخته‌شده در زمان ایمپورت از <code>index.json</code></td><td><code>dynamic.py</code>، <code>proto/</code></td></tr>
<tr><td><strong>انتقال</strong></td><td>WebSocket چندگانه با ایندکس درخواست؛ gRPC-web برای احراز هویت و آپلود</td><td><code>transports/</code></td></tr>
<tr><td><strong>RPC</strong></td><td><code>call(service, method, payload)</code> ← پیام پاسخ پارس‌شده</td><td><code>rpc.py</code></td></tr>
<tr><td><strong>کلاینت</strong></td><td>۷۴ متد سطح‌بالا: پیام، رسانه، گفتگو، تماس</td><td><code>client.py</code></td></tr>
<tr><td><strong>فریم‌ورک</strong></td><td>رویدادها، فیلترها، دیسپچر، FSM — به سبک تلگرون و پایروگرام</td><td><code>events.py</code>، <code>filters.py</code>، <code>fsm.py</code></td></tr>
</tbody>
</table>
</div>

<h2 id="honest">چه چیزی راستی‌آزمایی شده و چه چیزی نه</h2>

<div class="warn">
  <strong>قبل از اینکه کتابخانه را به یک حساب مهم بسپارید، این را بخوانید.</strong>
  <p>
    پروتکل، انتقال‌ها، انکودرها و پیلودهای کنفرانس در برابر یک کپچر واقعی
    مرورگر (فایل <code>.har</code>) و یک handshake زنده راستی‌آزمایی شده‌اند.
    اما در طول توسعه هیچ ورود کامل با یک حساب واقعی انجام نشد. اولین چیزی که
    باید با اطلاعات خودتان اجرا کنید این است:
    <code>await client.start()</code> و بعد
    <code>await client.create_meet_link()</code>.
  </p>
</div>

<div class="table-wrap">
<table>
<thead><tr><th>حوزه</th><th>وضعیت</th><th>مدرک</th></tr></thead>
<tbody>
<tr><td>کدگذاری protobuf</td><td><span class="badge ok">راستی‌آزمایی‌شده</span></td><td>بایت‌به‌بایت یکسان با فریم‌های کپچر‌شده برای <code>GenerateCallLink</code>، <code>GetWssURL</code>، <code>JoinGroupCall</code>، <code>SetLinkTitle</code></td></tr>
<tr><td>متادیتای handshake وب‌سوکت</td><td><span class="badge ok">راستی‌آزمایی‌شده</span></td><td>هر ۱۲ کلید <code>key_values</code> دقیقاً با مرورگر یکی است</td></tr>
<tr><td>جریان احراز هویت</td><td><span class="badge info">handshake زنده</span></td><td>به سرورهای «بله» رسید؛ <code>transactionHash</code> واقعی و کد <code>4401</code> برگرداند</td></tr>
<tr><td>انتقال gRPC-web</td><td><span class="badge info">handshake زنده</span></td><td><code>transactionHash</code> واقعی روی HTTP/2 دریافت شد</td></tr>
<tr><td>Bot API</td><td><span class="badge info">۴۰۱ زنده</span></td><td>درخواست به <code>tapi.bale.ai</code> می‌رسد و با خطای احراز هویت مورد انتظار رد می‌شود</td></tr>
<tr><td>نشست کامل لاگین‌شده</td><td><span class="badge">تست‌نشده</span></td><td>به اطلاعات شما نیاز دارد</td></tr>
</tbody>
</table>
</div>

<p><a href="limitations.html">محدودیت‌های کامل ←</a></p>
"""


# ----------------------------------------------------------------------
# 2. install
# ----------------------------------------------------------------------
INSTALL_FA = """
<h1>نصب</h1>
<p class="lead">
  bale xyz یک wheel خالص پایتون است با سه وابستگی زمان اجرا. بدون کامپایلر،
  بدون <code>protoc</code>، بدون مرحلهٔ build.
</p>

<h2 id="pip">نصب از PyPI</h2>

<pre><code>pip install bale-xyz</code></pre>

<p>
  اگر می‌خواهید واقعاً وارد اتاق تماس شوید، به پشتهٔ WebRTC لیوکیت هم نیاز دارید:
</p>

<pre><code>pip install "bale-xyz[voice]"</code></pre>

<blockquote>
  <p>
    نام ایمپورت <code>balexyz</code> است و نام توزیع <code>bale-xyz</code>.
    این تفکیک عمدی است: PyPI نویسه‌های <code>_</code> و <code>-</code> را یکی
    می‌کند، پس <code>balexyz</code> در بعضی ابزارها با نام ماژول تداخل پیدا
    می‌کرد.
  </p>
</blockquote>

<h2 id="requirements">پیش‌نیازها</h2>

<div class="table-wrap">
<table>
<thead><tr><th>مورد</th><th>نسخه</th><th>دلیل</th></tr></thead>
<tbody>
<tr><td>پایتون</td><td>۳.۱۰، ۳.۱۱، ۳.۱۲، ۳.۱۳</td><td>از union‌های <code>X | Y</code> و سینتکس مدرن بدون <code>match</code> استفاده می‌کند</td></tr>
<tr><td><code>protobuf</code></td><td>&gt;= 7.35.1, &lt; 8</td><td>ساخت پویای پیام‌ها</td></tr>
<tr><td><code>websockets</code></td><td>&gt;= 13.0</td><td>کانال اصلی RPC</td></tr>
<tr><td><code>httpx</code></td><td>&gt;= 0.27</td><td>gRPC-web، Bot API، آپلود</td></tr>
<tr><td><code>livekit</code></td><td>&gt;= 0.17</td><td>اختیاری — فقط برای ورود به اتاق تماس واقعی</td></tr>
</tbody>
</table>
</div>

<h2 id="venv">نصب ایزوله (پیشنهادی)</h2>

<pre><code>python -m venv .venv
source .venv/bin/activate        # Windows: .venv\\Scripts\\activate
pip install --upgrade pip
pip install "bale-xyz[voice]"</code></pre>

<h2 id="from-source">نصب از کد موجود در گیت‌هاب</h2>

<p>پس از باز کردن زیپ، سه گزینهٔ معادل دارید:</p>

<div class="steps">
<ol class="steps">
<li>
  <p><strong>مستقیم از پوشه</strong> — ساده‌ترین روش، و ویرایش‌های محلی را فوری اعمال می‌کند.</p>
  <pre><code>cd bale-xyz
pip install -e ".[voice]"</code></pre>
  <p>حالت editable یک پیوند <code>.pth</code> می‌سازد، پس <code>import balexyz</code> مستقیم از سورس می‌خواند.</p>
</li>
<li>
  <p><strong>از wheel ساخته‌شده</strong> — نزدیک‌ترین حالت به آنچه روی PyPI منتشر می‌شود.</p>
  <pre><code>cd bale-xyz
pip install build
python -m build --wheel
pip install dist/bale_xyz-1.0.0-py3-none-any.whl</code></pre>
</li>
<li>
  <p><strong>مستقیم از فایل زیپ</strong> — pip می‌تواند یک آرشیو را نصب کند.</p>
  <pre><code>pip install /path/to/bale-xyz-1.0.0.zip</code></pre>
  <p>اکستراها هم به همین شکل کار می‌کنند: <code>pip install "/path/to/bale-xyz-1.0.0.zip[voice]"</code>.</p>
</li>
</ol>
</div>

<h2 id="from-git">نصب از آدرس گیت</h2>

<pre><code># آخرین نسخهٔ main
pip install "git+https://github.com/iloveforduck/bale-xyz.git"

# تگ مشخص، همراه با اکستراها
pip install "bale-xyz[voice] @ git+https://github.com/iloveforduck/bale-xyz@v1.0.0"</code></pre>

<h2 id="verify">بررسی نصب</h2>

<p>کتابخانه یک CLI دارد که بدون هیچ اطلاعات ورود و بدون شبکه به پرسش‌های
مربوط به پروتکل پاسخ می‌دهد:</p>

<pre><code>bale-xyz info</code></pre>

<pre><code>bale-xyz 1.0.0
  services        : 52
  RPC methods     : 683
  wire codecs     : 1960
  index release   : web@5.5.1+169491</code></pre>

<p>و از داخل پایتون:</p>

<pre><code>import balexyz

print(balexyz.__version__)
print(len(balexyz.dynamic.INDEX.all_methods()), "RPCs")</code></pre>

<h2 id="troubleshooting">عیب‌یابی</h2>

<div class="table-wrap">
<table>
<thead><tr><th>علامت</th><th>راه‌حل</th></tr></thead>
<tbody>
<tr><td><code>ModuleNotFoundError: No module named 'balexyz'</code></td><td>احتمالاً در یک مفسر دیگر هستید. <code>python -c "import sys; print(sys.executable)"</code> را اجرا کنید و با همان مفسر نصب کنید.</td></tr>
<tr><td><code>TypeError: Descriptors cannot be created directly</code></td><td>یک <code>protobuf</code> قدیمی دارد نسخهٔ جدید را سایه می‌اندازد. <code>pip install -U "protobuf&gt;=7.35.1"</code>.</td></tr>
<tr><td><code>ResolutionImpossible</code> روی <code>protobuf</code></td><td>بستهٔ دیگری protobuf را به کمتر از ۷ قید کرده. برای bale xyz از یک venv جدا استفاده کنید.</td></tr>
<tr><td>wheel ساخته می‌شود ولی <code>index.json</code> نیست</td><td>از sdist یا ریپو نصب کنید، نه از پوشهٔ <code>src/</code> زیپ‌شدهٔ دستی — یا بخش <code>package-data</code> در <code>pyproject.toml</code> را بررسی کنید.</td></tr>
<tr><td><code>ImportError</code> روی <code>livekit</code></td><td>طبیعی است: اکسترای اختیاری است. <code>pip install "bale-xyz[voice]"</code>.</td></tr>
</tbody>
</table>
</div>

<div class="tip">
  <strong>ایندکس عمداً به یک نسخه قید شده است.</strong>
  <p>
    <code>index.json</code> پروتکل وب‌بیلد <code>5.5.1</code> را توصیف می‌کند.
    «بله» endpointها را بی‌خبر تغییر می‌دهد، پس ناهماهنگی به‌جای خرابی
    خاموش، خودش را به‌شکل یک RPC با خطای <code>UNIMPLEMENTED</code> نشان
    می‌دهد. برای ساخت دوباره روی باندل جدیدتر، بخش
    <a href="api-protocol.html#rebuild">بازسازی ایندکس</a> را ببینید.
  </p>
</div>
"""


# ----------------------------------------------------------------------
# 3. quickstart
# ----------------------------------------------------------------------
QUICKSTART_FA = """
<h1>شروع سریع</h1>
<p class="lead">پنج دقیقه از <code>pip install</code> تا فرستادن یک پیام و ساختن لینک تماس.</p>

<h2 id="hello">۱. سلام کنید</h2>

<div class="filename">hello.py</div>
<pre><code>import asyncio
from balexyz import Client


async def main() -> None:
    # A session string is "<user_id>:<jwt>". See the Authentication page.
    async with Client("256049633:eyJhbGciOi...") as client:
        print("logged in as", client.user_id)

        await client.send_message("987654321|1", "hello from bale xyz")
        await client.send_message("me", "note to self")


asyncio.run(main())</code></pre>

<div class="note">
  <strong>چه اتفاقی افتاد.</strong>
  <p>
    <code>async with</code> وب‌سوکت را وصل می‌کند، احراز هویت می‌کند و
    <code>GetMe</code> را صدا می‌زند تا <code>client.me</code> پر شود. peer
    با مقدار <code>"987654321|1"</code> همان شکل استاندارد <code>id|type</code>
    در «بله» است. برای شکل‌های کوتاه‌تر، بخش
    <a href="messaging.html#peers">آدرس‌دهی peer</a> را ببینید.
  </p>
</div>

<h2 id="meeting">۲. ساختن لینک تماس</h2>

<p>دقیقاً همان کاری که دکمهٔ «ساخت تماس» مرورگر انجام می‌دهد:</p>

<pre><code>meeting = await client.create_meet_link(title="Team sync", is_public=True)

print(meeting["link"])        # https://meet.bale.ai/i/zfqw-52pog-g5o5
print(meeting["expires_in"])  # 10800  → three hours</code></pre>

<h2 id="voice">۳. شروع کنفرانس صوتی‌محور برای یک گروه</h2>

<pre><code>result = await client.create_conference(
    "987654321|2",   # the group
    voice=True,      # ← audio only; video=False would enable the camera
)
call = result["group_call"]
print(call["id"], call["room"])</code></pre>

<h2 id="events">۴. واکنش به پیام‌های ورودی</h2>

<pre><code>@client.on_message()
async def handler(message):
    print(message.text, "from", message.sender_id)

    if message.text == "/ping":
        await message.reply("pong")


await client.run_forever()</code></pre>

<h2 id="bot">۵. یا استفاده از توکن ربات</h2>

<p>همان کلاس. تشخیص خودکار است — رشته‌ای که با <code>123456:ABC…</code> هم‌خوانی دارد، توکن ربات در نظر گرفته می‌شود.</p>

<pre><code>from balexyz import Client

bot = Client("123456789:AAH4x-veryLongTokenValueHere")

async with bot:
    me = await bot.get_me()
    print(me["username"])

    await bot.send_message("987654321|1", "beep")</code></pre>

<h2 id="offline">۶. کاوش بدون اطلاعات ورود</h2>

<p>برای آشنایی قبل از داشتن نشست بسیار مفید است:</p>

<pre><code>from balexyz import Client, dynamic

# Describe any of the 683 RPCs — request and response, no network
print(dynamic.describe("bale.meet.v1.Meet", "StartGroupCall"))

# Build a payload and look at the bytes
raw = dynamic.encode(
    "bale.meet.v1.Meet", "GenerateCallLink", {"isPublic": True}
)
print(raw.hex())   # 0801  — identical to the browser's frame</code></pre>

<h2 id="patterns">الگوهایی که وقت شما را نجات می‌دهند</h2>

<div class="grid grid-2">
  <div class="card">
    <h3>مهلت‌ها</h3>
    <p><code>Client(cred, timeout=30.0)</code> روی همهٔ RPCها، وب‌سوکت و Bot API اعمال می‌شود.</p>
  </div>
  <div class="card">
    <h3>غیرفعال کردن ذخیرهٔ نشست</h3>
    <p><code>Client(cred, session_dir="")</code> توکن‌ها را فقط در حافظه نگه می‌دارد. برای تست و CI عالی است.</p>
  </div>
  <div class="card">
    <h3>async یا مسدودکننده</h3>
    <p><code>await client.run()</code> یک کوروتین را انتظار می‌کشد؛ <code>client.run_forever()</code> مثل تلگرون مسدود می‌ماند.</p>
  </div>
  <div class="card">
    <h3>پرهیز از تلهٔ async</h3>
    <p>هرگز <code>asyncio.run()</code> را دوبار روی یک کلاینت صدا نزنید. برای هر پروسه یک حلقهٔ رویداد بسازید.</p>
  </div>
</div>

<h2 id="next">بعدی کجا برویم</h2>

<ul>
  <li><a href="auth.html">احراز هویت</a> — سه مسیر ورود و مصالحه‌هایشان</li>
  <li><a href="messaging.html">پیام‌ها و رسانه</a> — پاسخ، ویرایش، بازارسال، آپلود</li>
  <li><a href="conferences.html">کنفرانس و میت</a> — تمام سطح تماس</li>
  <li><a href="raw-rpc.html">RPC خام</a> — رسیدن به ۶۰۰ متد دیگر</li>
</ul>
"""


# ----------------------------------------------------------------------
# 4. auth
# ----------------------------------------------------------------------
AUTH_FA = """
<h1>احراز هویت</h1>
<p class="lead">
  <code>Client</code> سه نوع اطلاعات ورود می‌پذیرد و از روی رشته‌ای که به آن
  می‌دهید، مسیر کد مناسب را انتخاب می‌کند. ربات‌ها و نشست‌های کاربری به‌طور
  خودکار تشخیص داده می‌شوند.
</p>

<h2 id="matrix">کدام روش را استفاده کنم؟</h2>

<div class="table-wrap">
<table>
<thead><tr><th>روش</th><th>اطلاعات ورود</th><th>مناسب برای</th><th>نیاز به نصب اپ؟</th></tr></thead>
<tbody>
<tr><td><a href="#session">رشتهٔ نشست</a></td><td><code>"256049633:eyJ…"</code></td><td>سرور، اسکریپت، CI</td><td>قبلاً یک‌بار لاگین شده</td></tr>
<tr><td><a href="#browser">استخراج از مرورگر</a></td><td>هیچ — کوکی‌ها را می‌خواند</td><td>اسکریپت محلی، مهاجرت از وب</td><td>بله (لاگین در web.bale.ai)</td></tr>
<tr><td><a href="#phone">تلفن + کد</a></td><td><code>"989120000000"</code></td><td>استقرار تازهٔ headless</td><td>بله، برای دریافت پیامک</td></tr>
<tr><td><a href="#bot">توکن ربات</a></td><td><code>"123456:ABC…"</code></td><td>ربات‌ها، اعلان‌ها</td><td>خیر</td></tr>
</tbody>
</table>
</div>

<h2 id="session">رشتهٔ نشست</h2>

<p>شکل استاندارد <code>&lt;user_id&gt;:&lt;jwt&gt;</code> است. هر چیزی بعد از اولین دونقطه توکن است، پس JWTهای دارای نقطه هم مشکلی ندارند.</p>

<pre><code>from balexyz import Client

client = Client("256049633:eyJhbGciOiJIUzI1NiJ9.payload.signature")
await client.start()

print(client.user_id)      # 256049633
print(client.is_user)      # True</code></pre>

<p>یک‌بار که لاگین شدید آن را خروجی بگیرید و جای امنی نگه دارید:</p>

<pre><code>token = await client.export_session()
print(token)               # "256049633:eyJhbGciOi..."</code></pre>

<div class="danger">
  <strong>این رشته یعنی تصاحب کامل حساب.</strong>
  <p>
    هر کسی آن را داشته باشد می‌تواند پیام‌های شما را بخواند و بفرستد، حتی در
    گفتگوهای رمزگذاری‌شده. هرگز آن را commit نکنید، هرگز log نکنید، هرگز در
    issue نگذارید. مقدار پیش‌فرض <code>session_dir="./sessions"</code> آن را با
    دسترسی <code>0o600</code> می‌نویسد؛ برای نگهداری فقط در حافظه
    <code>session_dir=""</code> بدهید.
  </p>
</div>

<h2 id="browser">استخراج از مرورگر محلی</h2>

<p>
  کلاینت وب نشستش را در کوکی‌ها نگه می‌دارد. bale xyz می‌تواند آن‌ها را
  مستقیماً از پروفایل یک مرورگر لاگین‌شده بخواند — بدون رمز، بدون پیامک.
</p>

<pre><code>from balexyz import Client, Session

# Automatic: detects firefox / chrome / chromium / edge / brave / opera / vivaldi
session = Session.from_browser()

# Or be explicit
session = Session.from_firefox()                    # ~/.mozilla/firefox/...
session = Session.from_chromium("chrome")           # Windows, macOS, Linux
session = Session.from_chromium("edge", profile_path="/custom/profile")

client = Client(str(session))
await client.start()</code></pre>

<div class="table-wrap">
<table>
<thead><tr><th>سیستم‌عامل</th><th>پشتیبانی‌شده</th></tr></thead>
<tbody>
<tr><td>لینوکس</td><td><code>~/.config</code> بومی، Snap، Flatpak</td></tr>
<tr><td>ویندوز</td><td><code>%APPDATA%</code> / <code>%LOCALAPPDATA%</code></td></tr>
<tr><td>مک</td><td><code>~/Library/Application Support</code></td></tr>
<tr><td>اندروید (ترمکس)</td><td>مسیرهای <code>~/../usr/share</code></td></tr>
</tbody>
</table>
</div>

<div class="warn">
  <strong>کرومیوم هنگام اجرا پایگاه دادهٔ کوکی‌اش را قفل می‌کند.</strong>
  <p>
    اول مرورگر را ببندید. اگر نمی‌توانید، <code>profile_path</code> را به یک
    پوشهٔ پروفایل کپی‌شده اشاره دهید. روی مک ممکن است فایل
    <code>Cookies</code> با کلیدی از Keychain رمزگذاری شده باشد — bale xyz
    تلاشی برای رمزگشایی آن نمی‌کند.
  </p>
</div>

<h2 id="phone">شمارهٔ تلفن + کد پیامک</h2>

<p>
  جریان کار این است: <code>StartPhoneAuth</code> ← <code>ValidateCode</code> ←
  (اختیاری <code>ValidatePassword</code>). کلاینت این مسیر را برای شما طی
  می‌کند و اگر callback ندهید، با <code>input()</code> ساده از شما می‌پرسد.
</p>

<pre><code>from balexyz import Client

client = Client(
    "989120000000",
    phone_prompt=None,          # the number is already known
    code_prompt=None,           # → input("Enter verification code: ")
    password_prompt=None,       # → input("Two-factor password: ")
    session_name="work",
)
await client.start()</code></pre>

<h3 id="custom-prompts">کنترل پرسش‌ها به دست خودتان</h3>

<p>توابع پرسش می‌توانند sync یا async باشند و برای توقف می‌توانند exception بدهند:</p>

<pre><code>import asyncio

async def ask_code(prompt: str) -> str:
    # e.g. read from Redis, a web form, or a queue
    return await asyncio.to_thread(input, prompt)


client = Client(
    "989120000000",
    phone_prompt=lambda _: "989120000000",
    code_prompt=ask_code,
    password_prompt=lambda _: "my-2fa-password",
)</code></pre>

<h3 id="auth-states">سه نتیجهٔ ممکن</h3>

<div class="table-wrap">
<table>
<thead><tr><th>نتیجه</th><th>کلاینت چه می‌کند</th></tr></thead>
<tbody>
<tr><td>کد پذیرفته شد، حساب وجود دارد</td><td>نشست را ذخیره و فوراً وصل می‌شود</td></tr>
<tr><td>ورود دو‌مرحله‌ای فعال است</td><td><code>ValidateCode</code> هیچ JWT برنمی‌گرداند؛ کلاینت با <code>password_prompt</code>، <code>ValidatePassword</code> را صدا می‌زند</td></tr>
<tr><td>شمارهٔ جدید</td><td><code>AuthError</code> می‌دهد — ثبت‌نام (<code>SignUp</code>) خودکار انجام نمی‌شود؛ آن را از طریق <a href="raw-rpc.html">RPC خام</a> صدا بزنید</td></tr>
</tbody>
</table>
</div>

<div class="note">
  <strong>نحوهٔ ارسال کد بسته به حساب فرق دارد.</strong>
  <p>
    <code>StartPhoneAuth</code> مقدار <code>sentCodeType</code> را برمی‌گرداند.
    وقتی <code>3</code> باشد، کد به‌جای پیامک داخل اپ «بله» می‌آید — کلاینت
    متن پرسش را متناسب با آن تغییر می‌دهد. برای تلاش دوباره، متدهای
    <code>ResendCode</code> و <code>CancelCode</code> را در
    <code>bale.auth.v1.Auth</code> ببینید.
  </p>
</div>

<h2 id="bot">توکن ربات</h2>

<p>با الگوی <code>\d+:[A-Za-z0-9_-]{20,}</code> به‌طور خودکار تشخیص داده می‌شود:</p>

<pre><code>bot = Client("123456789:AAH4x-veryLongTokenValueHere")
await bot.start()

print(bot.is_bot)     # True
print((await bot.get_me())["first_name"])</code></pre>

<p>حالت ربات فقط با <code>https://tapi.bale.ai</code> حرف می‌زند — هرگز وب‌سوکت کاربر را باز نمی‌کند. بخش <a href="bots.html">Bot API</a> را ببینید.</p>

<h2 id="persistence">ذخیرهٔ نشست</h2>

<div class="table-wrap">
<table>
<thead><tr><th>آرگومان</th><th>پیش‌فرض</th><th>اثر</th></tr></thead>
<tbody>
<tr><td><code>session_dir</code></td><td><code>"./sessions"</code></td><td>پوشهٔ نگهداری نشست‌ها؛ رشتهٔ خالی ذخیره‌سازی را غیرفعال می‌کند</td></tr>
<tr><td><code>session_name</code></td><td>از روی شناسهٔ کاربر ساخته می‌شود</td><td>نام فایل داخل <code>session_dir</code></td></tr>
<tr><td><code>device_title</code></td><td><code>"bale xyz"</code></td><td>نامی که در «نشست‌های فعال» «بله» نشان داده می‌شود</td></tr>
</tbody>
</table>
</div>

<pre><code># ephemeral: nothing touches the disk
client = Client(cred, session_dir="")

# multiple accounts side by side
work = Client(cred_a, session_dir="sessions", session_name="work")
personal = Client(cred_b, session_dir="sessions", session_name="personal")</code></pre>

<h2 id="errors">خطاهای احراز هویت</h2>

<pre><code>from balexyz import AuthError, SessionError, ClientStateError

try:
    await client.start()
except AuthError as exc:
    print("rejected:", exc.code, exc.message)       # e.g. 4401 wrong code
except SessionError as exc:
    print("cookie extraction failed:", exc)
except ClientStateError as exc:
    print("client used before connecting:", exc)</code></pre>
"""


# ----------------------------------------------------------------------
# 5. messaging
# ----------------------------------------------------------------------
MESSAGING_FA = """
<h1>پیام‌ها و رسانه</h1>
<p class="lead">
  ارسال، پاسخ، ویرایش، بازارسال، واکنش و آپلود. هر متد با رشتهٔ peer، شناسهٔ
  خام یا <code>@username</code>ِ حل‌شده کار می‌کند.
</p>

<h2 id="peers">آدرس‌دهی peer</h2>

<p>«بله» یک گفتگو را با <code>(id, type)</code> شناسایی می‌کند. سه شکل متنی در همه‌جا پذیرفته می‌شود:</p>

<div class="table-wrap">
<table>
<thead><tr><th>شکل</th><th>نمونه</th><th>معنا</th></tr></thead>
<tbody>
<tr><td><code>"id|type"</code></td><td><code>"987654321|2"</code></td><td>شکل استاندارد روی شبکه</td></tr>
<tr><td>شناسهٔ خام</td><td><code>987654321</code></td><td>فرض بر این است که کاربر است</td></tr>
<tr><td>نام کاربری</td><td><code>"@bale_team"</code></td><td>به‌صورت تنبل حل می‌شود</td></tr>
<tr><td><code>"me"</code></td><td><code>"me"</code></td><td>پیام‌های ذخیره‌شدهٔ خودتان</td></tr>
</tbody>
</table>
</div>

<div class="table-wrap">
<table>
<thead><tr><th>نوع</th><th>ثابت</th><th>معنا</th></tr></thead>
<tbody>
<tr><td>۱</td><td><code>Peer.user</code></td><td>گفتگوی خصوصی</td></tr>
<tr><td>۲</td><td><code>Peer.group</code></td><td>گروه قدیمی</td></tr>
<tr><td>۳</td><td><code>Peer.channel</code></td><td>کانال پخش همگانی</td></tr>
<tr><td>۴</td><td><code>Peer.bot</code></td><td>حساب ربات</td></tr>
<tr><td>۵</td><td><code>Peer.supergroup</code></td><td>سوپرگروه مدرن</td></tr>
<tr><td>۶</td><td><code>Peer.thread</code></td><td>تاپیک انجمن</td></tr>
</tbody>
</table>
</div>

<pre><code>from balexyz import Peer

Peer.parse("987654321|2").to_dict()    # {"id": 987654321, "type": 2}
Peer.parse(987654321).to_dict()        # {"id": 987654321, "type": 1}
str(Peer.parse("@bale_team"))          # "@bale_team"</code></pre>

<h2 id="send">ارسال متن</h2>

<pre><code># plain
await client.send_message("987654321|1", "hello")

# reply to a specific message
await client.send_message("987654321|1", "see above", reply_to=12345)

# no notification sound
await client.send_message("987654321|1", "deploy finished", silent=True)</code></pre>

<p>امضای تابع:</p>

<div class="api">
  <div class="api-head"><span class="kw">async</span> <span class="name">send_message</span>(chat_id, text, *, reply_to=None, silent=False, edit=False)</div>
  <div class="api-body">
    <dl>
      <dt>chat_id</dt><dd>رشتهٔ peer، شناسهٔ خام یا <code>@username</code></dd>
      <dt>text</dt><dd>متن ساده؛ سرور markup را پارس نمی‌کند</dd>
      <dt>reply_to</dt><dd>شناسهٔ پیامی که به آن ارجاع می‌دهید</dd>
      <dt>silent</dt><dd>خاموش کردن نوتیفیکیشن</dd>
      <dt>edit</dt><dd>ارسال به <code>EditMessage</code> به‌جای <code>SendMessage</code></dd>
      <dt>returns</dt><dd>پیام خام پاسخ (<code>bale.messaging.v2</code>)</dd>
    </dl>
  </div>
</div>

<h2 id="edit-delete">ویرایش و حذف</h2>

<pre><code>await client.edit_message("987654321|1", message_id=12345, text="corrected")

# revoke=True deletes for everyone; False only for your own view
await client.delete_messages("987654321|1", [12345, 12346], revoke=True)</code></pre>

<p>روی شیء <code>Message</code> همان کار کوتاه‌تر است:</p>

<pre><code>await message.edit_text("new body")
await message.delete()
await message.seen()          # mark the chat as read</code></pre>

<h2 id="upload">فایل‌ها و رسانه</h2>

<p>
  «بله» یک RPC واحد برای «ارسال فایل» ندارد. مرورگر ابتدا یک جایگاه آپلود رزرو
  می‌کند، بایت‌ها را به یک آدرس Nasim می‌فرستد، و بعد پیامی می‌فرستد که به
  شناسهٔ فایل ارجاع می‌دهد. bale xyz هر سه لایه را به‌علاوهٔ میان‌برهای
  تک‌فراخوانی در اختیار شما می‌گذارد.
</p>

<h3 id="upload-three-steps">سه لایه</h3>

<div class="api">
  <div class="api-head"><span class="kw">async</span> <span class="name">upload_file</span>(path=None, *, data=None, name=None, mime_type="application/octet-stream", chat_id=None, kind="document", put=True)</div>
  <div class="api-body">
    <p>یک جایگاه رزرو کنید (<code>GetNasimFileUploadUrl</code>)، بعد بایت‌ها را با <code>PUT</code> به آدرس برگشتی بفرستید. یک ارجاع قابل استفادهٔ مجدد برمی‌گرداند.</p>
    <pre><code>info = await client.upload_file("report.pdf", mime_type="application/pdf")

info["file_id"]      # 99887766
info["url"]          # https://nasim.ble.ir/put/...
info["duplicate"]    # True → Bale already had these bytes; no PUT was made
info["size"]         # 184320
info["crc"]          # zlib.crc32 of the payload</code></pre>
    <p>برای توقف بعد از رزرو جایگاه و ارسال دستی بایت‌ها، <code>put=False</code> بدهید.</p>
  </div>
</div>

<div class="api">
  <div class="api-head"><span class="kw">async</span> <span class="name">send_file</span>(chat_id, path=None, *, data=None, name=None, mime_type="…", caption=None, kind="document", width=0, height=0, duration=0, reply_to=None, silent=False)</div>
  <div class="api-body">
    <p>آپلود و ارسال در یک فراخوانی. وقتی نمی‌خواهید ارجاع فایل را مدیریت کنید از این استفاده کنید.</p>
    <pre><code>await client.send_file("987654321|1", "report.pdf",
                       caption="Q4 numbers", mime_type="application/pdf")</code></pre>
  </div>
</div>

<div class="api">
  <div class="api-head"><span class="kw">async</span> <span class="name">download_file</span>(file_id, *, ciphertext=False) → bytes</div>
  <div class="api-body">
    <p>شناسه را به یک آدرس CDN تبدیل کنید (<code>GetNasimFileUrl</code>) و دانلودش کنید. اگر فقط لینک را می‌خواهید از <code>get_file_url()</code> استفاده کنید.</p>
  </div>
</div>

<h3 id="media-shortcuts">میان‌برهای رسانه</h3>

<p>
  این‌ها نوع MIME درست و variant با نام <code>ext</code> را تنظیم می‌کنند تا
  گیرنده به‌جای سنجاقک، یک حباب عکس ببیند:
</p>

<div class="table-wrap">
<table>
<thead><tr><th>متد</th><th>MIME</th><th>variant ‏<code>ext</code></th><th>متادیتای اضافه</th></tr></thead>
<tbody>
<tr><td><code>send_photo</code></td><td><code>image/jpeg</code></td><td><code>documentExPhoto</code></td><td><code>width</code>، <code>height</code></td></tr>
<tr><td><code>send_video</code></td><td><code>video/mp4</code></td><td><code>documentExVideo</code></td><td><code>width</code>، <code>height</code>، <code>duration</code></td></tr>
<tr><td><code>send_voice</code></td><td><code>audio/ogg</code></td><td><code>documentExVoice</code></td><td><code>duration</code></td></tr>
<tr><td><code>send_audio</code></td><td><code>audio/mpeg</code></td><td><code>documentExAudio</code></td><td><code>duration</code></td></tr>
<tr><td><code>send_document</code></td><td>دلخواه شما</td><td>ندارد</td><td>—</td></tr>
</tbody>
</table>
</div>

<pre><code>await client.send_photo("987654321|1", "cat.jpg", caption="look", width=1280, height=960)
await client.send_voice("987654321|1", "note.ogg", duration=12)
await client.send_document("987654321|1", "invoice.pdf", name="invoice.pdf",
                           mime_type="application/pdf")</code></pre>

<div class="warn">
  <strong>چرا ابعاد عملاً اختیاری نیستند.</strong>
  <p>
    Protobuf 3 زیرپیامی را که همهٔ فیلدهایش مقدار پیش‌فرض دارند سریال نمی‌کند،
    پس یک variant خالی <code>ext</code> روی شبکه محو می‌شود و فایل به‌شکل یک
    سند ساده نمایش داده می‌شود. برای عکس‌ها <code>width</code>/<code>height</code>
    واقعی و برای صدا و ویدئو <code>duration</code> بدهید؛ اگر ندهید، کتابخانه
    یک <code>1</code> بی‌خطر جایگزین می‌کند تا variant زنده بماند.
  </p>
</div>

<h3 id="upload-quota">سهمیه</h3>

<pre><code>limits = await client.get_upload_limits()
print(limits["upload_limit_bytes"], limits["permanent_max_bytes"])</code></pre>

<h3 id="encoding-note">پیلود در عمل چه شکلی است</h3>

<p>
  <code>documentMessage</code> روی فیلدهای شناسه هیچ wrapper ندارد — این
  رایج‌ترین منبع آپلودهای خراب در کتابخانه‌های دیگر است:
</p>

<pre><code>{
  "documentMessage": {
    "fileId":     99887766,          # int64, NOT {"value": ...}
    "accessHash": 0,                 # int64, NOT {"value": ...}
    "fileSize":   184320,            # int32
    "name":       "report.pdf",
    "mimeType":   "application/pdf",
    "caption":    {"text": "Q4"},    # singular, not "captions"
    "ext":        {"documentExPhoto": {"w": 1280, "h": 960}}
  }
}</code></pre>

<p>
  این رفتار در <code>tests/test_media.py</code> قید شده است، جایی که descriptor
  واقعی کدگذاری و رمزگشایی می‌شود و به یک dict خام اعتماد نمی‌شود.
</p>

<h2 id="message-object">شیء <code>Message</code></h2>

<p>پیام‌های ورودی در قالب <code>Message</code> با ۵۷ عضو عمومی می‌آیند. موارد مفید:</p>

<div class="table-wrap">
<table>
<thead><tr><th>عضو</th><th>برمی‌گرداند</th></tr></thead>
<tbody>
<tr><td><code>message.text</code></td><td>متن ساده، یا خالی برای پیام‌های فقط‌رسانه</td></tr>
<tr><td><code>message.id</code> / <code>message_id</code></td><td>شناسهٔ پیام</td></tr>
<tr><td><code>message.sender_id</code></td><td>شناسهٔ peer فرستنده</td></tr>
<tr><td><code>message.chat_id</code></td><td>شناسهٔ peer گفتگو</td></tr>
<tr><td><code>message.is_outgoing</code></td><td>توسط شما ارسال شده</td></tr>
<tr><td><code>message.is_reply</code></td><td>به پیام دیگری ارجاع می‌دهد</td></tr>
<tr><td><code>message.photo</code> / <code>document</code> / <code>video</code> / <code>voice</code> / <code>audio</code></td><td>دسترسی‌های رسانه، یا <code>None</code></td></tr>
<tr><td><code>message.buttons</code></td><td>ردیف‌های کیبورد درون‌خطی</td></tr>
<tr><td><code>message.command</code> / <code>command_args</code></td><td><code>"/start"</code> و آرگومان‌های بعد از آن</td></tr>
<tr><td><code>message.content</code></td><td>بدنهٔ ساخت‌یافتهٔ رمزگشایی‌شده</td></tr>
</tbody>
</table>
</div>

<p>کنش‌ها:</p>

<pre><code>await message.reply("got it")
await message.answer("also works")          # alias for reply
await message.forward("555|1")
await message.copy("555|1")
await message.react("❤️")
await message.remove_reaction()
await message.pin()                          # pin in the chat
await message.download("/tmp/photo.jpg")</code></pre>

<h2 id="chat-helper">شیء <code>Chat</code></h2>

<pre><code>chat = await client.get_chat("987654321|2")

chat.title            # group name
chat.is_group         # True
await chat.send("hello everyone")
await chat.send_action("typing")
history = await chat.load_history(limit=50)</code></pre>

<h2 id="history">تاریخچه و جستجو</h2>

<pre><code>page = await client.get_history("987654321|2", limit=50)
for msg in page.get("messages", []):
    print(msg["id"], msg.get("text", "")[:40])

# paginate backwards
older = await client.get_history("987654321|2", limit=50, before=min_id)

await client.search_messages("987654321|2", "invoice", limit=20)
await client.search_users("sara", limit=10)</code></pre>

<h2 id="typing">نشانگر «در حال نوشتن»</h2>

<pre><code>await client.send_typing("987654321|1")              # "typing"
await client.send_typing("987654321|1", "uploading")  # other actions</code></pre>
"""


# ----------------------------------------------------------------------
# 6. chats
# ----------------------------------------------------------------------
CHATS_FA = """
<h1>گفتگوها، گروه‌ها و کاربران</h1>
<p class="lead">
  فهرست گفتگوها، خواندن تاریخچه، و آن چند RPC مدیریت گروه که wrapper راحتی
  دارند. بقیه فقط یک <a href="raw-rpc.html">فراخوانی خام</a> فاصله دارند.
</p>

<h2 id="dialogs">گفتگوها</h2>

<pre><code>page = await client.get_dialogs(limit=100)

for dialog in page.get("dialogs", []):
    print(dialog["peer"], dialog.get("title"))</code></pre>

<p>هر ورودی شامل peer، آخرین پیام، شمارنده‌های خوانده‌نشده و وضعیت سنجاق است.</p>

<h2 id="chat-object">یک گفتگو</h2>

<pre><code>chat = await client.get_chat("987654321|2")

chat.title
chat.is_private / chat.is_group / chat.is_channel
chat.full_name
chat.mention()                # "@..." for usernames
await chat.send("hello")
await chat.send_action("typing")
await chat.load_history(limit=50)
await chat.leave()</code></pre>

<div class="api">
  <div class="api-head"><span class="kw">async</span> <span class="name">get_chat</span>(chat_id) → dict</div>
  <div class="api-body"><p>هر شکل peer را به یک رکورد گفتگو تبدیل می‌کند. پاسخ رمزگشایی‌شدهٔ <code>bale.groups</code> / <code>bale.users</code> را به‌صورت dict برمی‌گرداند.</p></div>
</div>

<h2 id="history">تاریخچه</h2>

<pre><code>page = await client.get_history("987654321|2", limit=50)

for msg in page.get("messages", []):
    print(msg.get("id"), msg.get("text", "")[:60])

# older pages: pass the smallest id you already have
older = await client.get_history("987654321|2", limit=50, before=minimum_id)</code></pre>

<div class="note">
  <strong>کلیدها snake_case هستند.</strong>
  <p>
    هر dict برگشتی از <code>get_history</code>، <code>get_chat</code> و
    همتایانش در هر سطح تودرتو به snake_case نرمال می‌شود. این عمدی است: AST
    بازیابی‌شدهٔ پروتکل از camelCase استفاده می‌کند و ترکیب این دو نگارش در
    نسخه‌های اولیه بی‌سروصدا تولید لینک را خراب می‌کرد.
  </p>
</div>

<h2 id="groups">گروه‌ها</h2>

<div class="table-wrap">
<table>
<thead><tr><th>متد</th><th>چه می‌کند</th></tr></thead>
<tbody>
<tr><td><code>create_group(title, members=())</code></td><td>یک گروه می‌سازد، با امکان افزودن اعضای اولیه</td></tr>
<tr><td><code>get_group_info(chat_id)</code></td><td>رکورد کامل گروه: اعضا، دسترسی‌ها، لینک دعوت</td></tr>
<tr><td><code>add_group_member(chat_id, user)</code></td><td>یک عضو اضافه می‌کند</td></tr>
<tr><td><code>remove_group_member(chat_id, user)</code></td><td>یک عضو را حذف می‌کند</td></tr>
</tbody>
</table>
</div>

<pre><code>group = await client.create_group("Deploy alerts", members=["111|1", "222|1"])
info = await client.get_group_info("987654321|2")
await client.add_group_member("987654321|2", "333|1")
await client.remove_group_member("987654321|2", "333|1")</code></pre>

<p>
  سرویس کامل <code>bale.groups.v1.Groups</code> <strong>۵۰</strong> متد دارد
  (ویرایش عنوان، لینک دعوت، دسترسی‌ها، مسدودسازی، حقوق مدیر و…). فهرستشان با:
</p>

<pre><code>bale-xyz methods -s bale.groups.v1.Groups</code></pre>

<h2 id="users">کاربران</h2>

<pre><code>me = await client.get_me()

found = await client.search_users("sara", limit=10)
for user in found.get("users", []):
    print(user["id"], user.get("firstName") or user.get("first_name"))</code></pre>

<p>شیء <code>User</code> موارد <code>full_name</code>، <code>mention()</code>، <code>phone</code>، <code>is_self</code> و کنش‌های <code>send_message</code>، <code>block</code>، <code>unblock</code> را در اختیار می‌گذارد.</p>

<h2 id="search">جستجو</h2>

<pre><code>await client.search_messages("987654321|2", "invoice", limit=20)
await client.search_users("+98912", limit=5)
await client.resolve_username("@bale_team")</code></pre>

<h2 id="self">حساب خودتان</h2>

<pre><code>client.user_id      # int
client.me           # dict from GetMe
client.is_user      # True for sessions
client.is_bot       # True for bot tokens
await client.send_message("me", "saved message")</code></pre>
"""


# ----------------------------------------------------------------------
# 7. conferences
# ----------------------------------------------------------------------
CONFERENCES_FA = """
<h1>کنفرانس و میت</h1>
<p class="lead">
  هر <strong>۳۰</strong> متد <code>bale.meet.v1.Meet</code> یک wrapper تایپ‌شده
  دارد. صدا پیش‌فرض است و ویدئو opt-in. پیلودهای چهار تماس اصلی بایت‌به‌بایت
  در برابر یک کپچر واقعی مرورگر راستی‌آزمایی شده‌اند.
</p>

<div class="success">
  <strong>اول صدا، عمداً.</strong>
  <p>
    <code>create_conference(..., voice=True)</code> متد
    <code>StartGroupCall</code> را با <code>video=False</code> می‌فرستد. این
    دقیقاً کاری است که کلاینت وب برای اتاق صوتی انجام می‌دهد — دوربین خاموش
    می‌ماند و هیچ ترک ویدئویی منتشر نمی‌شود.
  </p>
</div>

<h2 id="vocabulary">سه چیز متفاوت که مردم «یک تماس» می‌نامند</h2>

<div class="table-wrap">
<table>
<thead><tr><th>چیز</th><th>نقطهٔ ورود</th><th>طول عمر</th><th>شرکت‌کنندگان</th></tr></thead>
<tbody>
<tr><td><strong>لینک میت</strong></td><td><code>create_meet_link()</code></td><td>اتاق ماندگار با یک URL</td><td>هر کسی که لینک را دارد</td></tr>
<tr><td><strong>کنفرانس گروهی</strong></td><td><code>create_conference(peer)</code></td><td>وابسته به یک گفتگو</td><td>اعضای گفتگو</td></tr>
<tr><td><strong>تماس خصوصی</strong></td><td><code>start_call(peer)</code></td><td>دو نفره، زنگ می‌زند</td><td>دو نفر</td></tr>
</tbody>
</table>
</div>

<h2 id="meet-link">ساختن لینک میت</h2>

<p>دقیقاً همان دکمهٔ «ساخت تماس» مرورگر، بازتولیدشده:</p>

<pre><code>meeting = await client.create_meet_link(
    title="Team sync",     # optional; triggers SetLinkTitle
    is_public=True,        # anyone with the URL can join
    voice=True,            # audio-only room
)

meeting["link"]                  # https://meet.bale.ai/i/zfqw-52pog-g5o5
meeting["expires_in"]            # 10800 seconds → 3 hours
meeting["group_call"]["id"]      # 3989589941225409291
meeting["group_call"]["mode"]    # 3 → multi-peer</code></pre>

<div class="api">
  <div class="api-head"><span class="kw">async</span> <span class="name">create_meet_link</span>(*, title=None, is_public=True, voice=True)</div>
  <div class="api-body">
    <dl>
      <dt>emits</dt><dd><code>GenerateCallLink</code> ← <code>SetLinkTitle</code> (فقط اگر عنوان داده شود)</dd>
      <dt>returns</dt><dd><code>{link, expires_in, group_call}</code></dd>
    </dl>
  </div>
</div>

<h2 id="group-call">کنفرانس گروهی</h2>

<pre><code>result = await client.create_conference(
    "987654321|2",       # the group peer
    voice=True,          # False → video
    mode="group",        # "group" | "multi_peer" | "live"
    public=False,
    title=None,
    invitees=(),
)

call = result["group_call"]
print(call["id"], call["room"], call["voice"])</code></pre>

<div class="table-wrap">
<table>
<thead><tr><th><code>mode</code></th><th>عدد</th><th>معادل در مرورگر</th><th><code>video</code></th></tr></thead>
<tbody>
<tr><td><code>"group"</code></td><td>۲</td><td>اتاق صوتی/تصویری گروهی</td><td><code>False</code> ← فقط صدا</td></tr>
<tr><td><code>"multi_peer"</code></td><td>۳</td><td><code>startMultiPeerCall</code> در باندل JS</td><td><code>False</code> ← فقط صدا</td></tr>
<tr><td><code>"live"</code></td><td>۴</td><td>پخش زنده</td><td><code>False</code></td></tr>
</tbody>
</table>
</div>

<div class="note">
  <strong>دربارهٔ <code>startMultiPeerCall</code>.</strong>
  <p>
    این شناسه در باندل وب وجود دارد اما <em>در پروتکل نیست</em>. یک کمکی
    سمت کلاینت است که در نهایت <code>StartGroupCall</code> را با
    <code>mode=3</code> صدا می‌زند. bale xyz آن را به
    <code>mode="multi_peer"</code> نگاشت می‌کند، به‌جای آنکه متدی اختراعی
    بسازد.
  </p>
</div>

<h2 id="join">پیوستن و واقعاً وصل شدن</h2>

<p>پیوستن دو سیستم جداگانه است — یک RPC برای عضویت، بعد یک اتصال WebRTC:</p>

<pre><code>conn = await client.join_conference(
    call_id,
    name="Alice",
    connect=False,        # just the RPC, returns a token
)

conn.room             # livekit room name
conn.token            # JWT for the media server
conn.permissions.can_publish

# now attach the media transport
room = await conn.connect()      # needs pip install "bale-xyz[voice]"</code></pre>

<ol class="steps">
<li><strong>RPC: <code>JoinGroupCall</code></strong> — پیلود <code>{callId, name:{text}}</code>. پاسخ، <code>groupCall.token</code> را حمل می‌کند، یک JWT لیوکیت که ادعاهایش شامل <code>room</code>، <code>canPublish</code>، <code>canSubscribe</code> و <code>sub</code> (شناسهٔ کاربری شما) است.</li>
<li><strong>حل سرور رسانه:</strong> <code>GetWssURL</code> با شناسهٔ تماس، آدرس نود را برمی‌گرداند، مثلاً <code>wss://meet-gwbm5.ble.ir</code>.</li>
<li><strong>WebRTC</strong> — اتصال به <code>wss://&lt;node&gt;/rtc/v1?access_token=…&amp;join_request=…</code>، مذاکرهٔ SDP و تبادل ICE.</li>
</ol>

<h2 id="private">تماس‌های خصوصی دو نفره</h2>

<pre><code>await client.start_call("555|1", voice=True)     # ringing
await client.receive_call(call_id)               # mark as ringing on your side
await client.accept_call(call_id)                # answer
await client.discard_call(call_id)               # hang up</code></pre>

<h2 id="moderation">مدیریت یک اتاق زنده</h2>

<pre><code>await client.mute_participant(call_id, "111|1", muted=True)
await client.remove_from_call(call_id, identity="spammer", block=True)
await client.raise_hand(call_id, "identity-42")
await client.lower_hand(call_id, "identity-42")
await client.send_call_reaction(call_id, "❤️")
await client.update_call_layout(call_id, "grid")

# approval flow for locked rooms
await client.ask_to_join_call(call_id, name="Bob")
await client.answer_join_request(call_id, requester="req-7", allow=True)</code></pre>

<h2 id="record">ضبط، پخش، بررسی</h2>

<pre><code>await client.start_call_recording(call_id, quality="high")
await client.stop_call_recording(call_id)

key = await client.start_call_stream("555|1", rtmp_server="rtmp://live/…")
await client.delete_call_stream("555|1")

await client.get_call("987654321|2")     # active call for a chat, or None
await client.get_ongoing_calls()         # every live call on the account
await client.get_call_logs(limit=20)
await client.delete_call_logs([call_id])
await client.get_call_state(call_id)
await client.submit_call_feedback(call_id, rate=5, opinion="clear audio")</code></pre>

<h2 id="links">لینک‌های تماس</h2>

<pre><code>link = await client.generate_call_link(call_id, public=True, title="Standup")
await client.set_call_link_title(call_id, "Renamed", link=link["link"])
details = await client.get_call_link_details(link["link"])</code></pre>

<div class="warn">
  <strong>یک ناهمواری که بهتر است بدانید.</strong>
  <p>
    <code>GenerateCallLink</code> مقدار <code>callId</code> را به‌صورت int64
    خام می‌گیرد، اما <code>SetLinkTitle</code> انتظار
    <code>callId: {value: …}</code> دارد. این عدم‌تقارن در خود پروتکل است، نه
    باگ کتابخانه — هر دو مدیریت شده‌اند و <code>tests/test_meet_capture.py</code>
    این تفاوت را قید می‌کند.
  </p>
</div>

<h2 id="coverage">جدول پوشش</h2>

<div class="table-wrap">
<table>
<thead><tr><th>RPC</th><th>متد کلاینت</th><th>راستی‌آزمایی‌شده با HAR</th></tr></thead>
<tbody>
<tr><td><code>StartGroupCall</code></td><td><code>create_conference</code></td><td>اسکیما</td></tr>
<tr><td><code>GenerateCallLink</code></td><td><code>create_meet_link</code></td><td><span class="badge ok">بایت‌ها</span></td></tr>
<tr><td><code>SetLinkTitle</code></td><td><code>set_call_link_title</code></td><td>اسکیما</td></tr>
<tr><td><code>GetWssURL</code></td><td><code>join_conference</code></td><td><span class="badge ok">بایت‌ها</span></td></tr>
<tr><td><code>JoinGroupCall</code></td><td><code>join_conference</code></td><td><span class="badge ok">بایت‌ها</span></td></tr>
<tr><td><code>GetOngoingCalls</code></td><td><code>get_ongoing_calls</code></td><td>پاسخ</td></tr>
<tr><td><code>GetCallLogs</code></td><td><code>get_call_logs</code></td><td>پاسخ</td></tr>
<tr><td colspan="3"><em>… ۲۳ مورد باقی‌مانده هم پوشش داده شده‌اند و با <code>bale-xyz methods -s bale.meet.v1.Meet</code> فهرست می‌شوند</em></td></tr>
</tbody>
</table>
</div>

<p><a href="har-verification.html">بایت‌ها چطور راستی‌آزمایی شدند ←</a></p>

<h2 id="escape">دریچهٔ فرار</h2>

<pre><code>await client.call("bale.meet.v1.Meet", "GetCallState", {"callId": 123})</code></pre>
"""


# ----------------------------------------------------------------------
# 8. bots
# ----------------------------------------------------------------------
BOTS_FA = """
<h1>Bot API</h1>
<p class="lead">
  وقتی توکن ربات بدهید، <code>Client</code> به <code>https://tapi.bale.ai</code>
  سوییچ می‌کند — JSON با شکل تلگرام، بدون WebSocket. کلاس <code>BotApi</code> هم
  به‌تنهایی قابل استفاده است.
</p>

<h2 id="detect">تشخیص خودکار</h2>

<pre><code>from balexyz import Client

bot = Client("123456789:AAH4x-veryLongTokenValueHere")
await bot.start()

print(bot.is_bot)          # True
print(bot.is_user)         # False</code></pre>

<p>
  شکل توکن <code>\\d+:[A-Za-z0-9_-]{20,}</code> است. هر چیز دیگری اطلاعات ورود
  کاربر در نظر گرفته می‌شود. می‌توانید صریح هم باشید:
</p>

<pre><code>client = Client(bot_token="123456789:AAH…")
client = Client("ignored", bot_token="123456789:AAH…")   # bot wins</code></pre>

<h2 id="standalone">کلاس مستقل <code>BotApi</code></h2>

<pre><code>from balexyz import BotApi

bot = BotApi("123456789:AAH…")
me = await bot.get_me()

await bot.call("sendMessage", chat_id="987654321|1", text="hello")
await bot.close()</code></pre>

<h2 id="methods">متدها</h2>

<div class="table-wrap">
<table>
<thead><tr><th>متد</th><th>توضیح</th></tr></thead>
<tbody>
<tr><td><code>get_me()</code></td><td>هویت ربات</td></tr>
<tr><td><code>send_message(chat_id, text, **params)</code></td><td>پارامترهای اضافه عیناً عبور می‌کنند</td></tr>
<tr><td><code>edit_message_text(chat_id, message_id, text, **params)</code></td><td></td></tr>
<tr><td><code>delete_message(chat_id, message_id)</code></td><td></td></tr>
<tr><td><code>send_photo</code> / <code>send_video</code> / <code>send_document</code> / <code>send_voice</code> / <code>send_audio</code></td><td>شناسهٔ فایل، URL یا آپلود می‌پذیرد</td></tr>
<tr><td><code>send_location(chat_id, latitude, longitude)</code></td><td></td></tr>
<tr><td><code>send_chat_action(chat_id, action)</code></td><td>typing، uploading_photo و…</td></tr>
<tr><td><code>get_chat(chat_id)</code></td><td></td></tr>
<tr><td><code>get_updates(offset=None, timeout=None, limit=None)</code></td><td>long polling</td></tr>
<tr><td><code>iter_updates()</code></td><td>wrapper مولد async</td></tr>
<tr><td><code>set_webhook</code> / <code>delete_webhook</code> / <code>get_webhook_info</code></td><td></td></tr>
<tr><td><code>answer_callback_query</code></td><td></td></tr>
<tr><td><code>set_my_commands</code></td><td>منوی دستورها</td></tr>
<tr><td><code>call(method, **params)</code></td><td>هر چیزی که پوشش داده نشده</td></tr>
</tbody>
</table>
</div>

<h2 id="polling">long polling</h2>

<pre><code>import asyncio

async def main():
    bot = BotApi("123456789:AAH…")
    offset = None

    while True:
        updates = await bot.get_updates(offset=offset, timeout=30)
        for update in updates.get("result", []):
            offset = update["update_id"] + 1
            message = update.get("message") or {}
            if message.get("text") == "/start":
                await bot.send_message(message["chat"]["id"], "welcome")

asyncio.run(main())</code></pre>

<h2 id="webhook">Webhook</h2>

<pre><code>await bot.set_webhook(url="https://example.com/bale", secret_token="s3cret")
info = await bot.get_webhook_info()
print(info["url"], info["pending_update_count"])
await bot.delete_webhook()</code></pre>

<h2 id="errors">خطاها</h2>

<pre><code>from balexyz import BotApiError

try:
    await bot.send_message("bad", "x")
except BotApiError as exc:
    print(exc.code, exc.description, exc.method)   # 400 … "sendMessage"</code></pre>

<h2 id="verify">اینجا چه چیزی راستی‌آزمایی شده</h2>

<div class="note">
  <strong>endpoint و مسیر خطا به‌صورت زنده تست شده‌اند.</strong>
  <p>
    درخواست‌ها به <code>tapi.bale.ai</code> می‌رسند و برای توکن نامعتبر
    <code>401</code> مورد انتظار برمی‌گردانند، که شکل URL، هدرها و پوشش JSON را
    تأیید می‌کند. فراخوانی‌های موفق ربات به یک توکن واقعی نیاز دارند.
  </p>
</div>
"""


# ----------------------------------------------------------------------
# 9. events
# ----------------------------------------------------------------------
EVENTS_FA = """
<h1>رویدادها و دیسپچر</h1>
<p class="lead">
  عمداً دو سبک decorator: <code>@client.on_event(NewMessage)</code> تلگرون و
  <code>@client.on_message(filters.command("start"))</code> پایروگرام. handlerها
  می‌توانند sync یا async باشند.
</p>

<h2 id="decorators">سه decorator</h2>

<div class="api">
  <div class="api-head"><span class="name">on_message</span>(filter=None)</div>
  <div class="api-body"><p>یک handler برای <code>NewMessage</code> ثبت می‌کند. callback یک <code>Message</code> می‌گیرد.</p></div>
</div>

<div class="api">
  <div class="api-head"><span class="kw">async</span> <span class="name">on_event</span>(*event_classes)</div>
  <div class="api-body"><p>یک handler برای یک یا چند کلاس رویداد، مثل <code>Reaction</code> یا <code>ChatAction</code>، ثبت می‌کند.</p></div>
</div>

<div class="api">
  <div class="api-head"><span class="name">on_update</span>(handler)</div>
  <div class="api-body"><p>فریم‌های خام <code>ws_update</code> به‌صورت dict — بدون رمزگشایی، حداکثر وفاداری.</p></div>
</div>

<pre><code>from balexyz import Client, NewMessage, filters

client = Client("256049633:eyJ…")


@client.on_message()
async def everything(message):
    print(message.text)


@client.on_message(filters.command("start"))
async def start(message):
    await message.reply("hello!")


@client.on_message(filters.command("ping"))
async def ping(message):
    await message.reply("pong")


@client.on_message(filters.regex(r"^order #(\\d+)$"))
async def order(message):
    print("order id:", message.matches[1])


@client.on_update
def raw(update: dict):
    print("raw frame", update.get("update"))


await client.run_forever()</code></pre>

<h2 id="filters">فیلترها</h2>

<div class="table-wrap">
<table>
<thead><tr><th>فیلتر</th><th>چه چیزی را می‌گیرد</th></tr></thead>
<tbody>
<tr><td><code>filters.command("start")</code></td><td><code>/start</code> و <code>/start@bot</code></td></tr>
<tr><td><code>filters.regex(pattern)</code></td><td>روی <code>message.text</code>؛ گروه‌ها در <code>message.matches</code></td></tr>
<tr><td><code>filters.text</code></td><td>متن غیرخالی دارد</td></tr>
<tr><td><code>filters.private</code> / <code>group</code> / <code>channel</code></td><td>نوع گفتگو</td></tr>
<tr><td><code>filters.incoming</code> / <code>outgoing</code></td><td>جهت</td></tr>
<tr><td><code>filters.photo</code> / <code>document</code> / <code>voice</code> و…</td><td>نوع رسانه</td></tr>
<tr><td><code>filters.chat(id)</code> / <code>from_user(id)</code></td><td>محدود کردن دامنه</td></tr>
<tr><td><code>filters.all</code></td><td>همه‌چیز (پیش‌فرض)</td></tr>
<tr><td><code>f1 &amp; f2</code>، <code>f1 | f2</code>، <code>~f1</code></td><td>و، یا، نه</td></tr>
</tbody>
</table>
</div>

<pre><code>from balexyz import filters

@client.on_message(filters.private &amp; filters.text)
async def dm(message): ...

@client.on_message(filters.chat("987654321|2") &amp; filters.command("deploy"))
async def deploy(message): ...

@client.on_message(filters.photo | filters.video,)
async def media(message): ...

@client.on_message(~filters.outgoing)
async def only_incoming(message): ...</code></pre>

<h2 id="event-types">انواع رویداد</h2>

<div class="table-wrap">
<table>
<thead><tr><th>کلاس</th><th>کِی رخ می‌دهد</th><th>اعضای مفید</th></tr></thead>
<tbody>
<tr><td><code>NewMessage</code></td><td>پیامی می‌رسد یا فرستاده می‌شود</td><td><code>text</code>، <code>reply()</code>، <code>delete()</code>، <code>react()</code>، <code>get_fsm_context()</code></td></tr>
<tr><td><code>MessageEdited</code></td><td>محتوا تغییر می‌کند</td><td><code>message</code></td></tr>
<tr><td><code>MessageSent</code></td><td>تأیید تحویل برای پیام خودتان</td><td><code>raw</code></td></tr>
<tr><td><code>MessageDeleted</code></td><td>پیامی حذف می‌شود</td><td><code>raw</code></td></tr>
<tr><td><code>MessageRead</code></td><td>رسید خواندن</td><td><code>is_inbox</code></td></tr>
<tr><td><code>Reaction</code></td><td>کسی واکنش نشان می‌دهد</td><td><code>raw</code></td></tr>
<tr><td><code>ChatAction</code></td><td>پیوستن / ترک کردن / اخراج / تغییر عنوان</td><td><code>user_joined()</code>، <code>user_left()</code>، <code>user_kicked()</code>، <code>reply()</code></td></tr>
<tr><td><code>CallbackQuery</code></td><td>دکمهٔ درون‌خطی زده می‌شود</td><td><code>data_str</code>، <code>answer()</code>، <code>edit()</code></td></tr>
<tr><td><code>UserTyping</code></td><td>وضعیت در حال نوشتن</td><td><code>is_typing</code></td></tr>
<tr><td><code>UserUpdate</code></td><td>آنلاین / آفلاین / تغییر پروفایل</td><td><code>is_online</code>، <code>is_offline</code></td></tr>
<tr><td><code>JoinRequest</code></td><td>کسی می‌خواهد به گروه بپیوندد</td><td><code>approve()</code>، <code>decline()</code></td></tr>
<tr><td><code>Raw</code></td><td>هر چیزی که کتابخانه هنوز مدل نمی‌کند</td><td><code>kind</code>، <code>data</code></td></tr>
</tbody>
</table>
</div>

<pre><code>from balexyz.events import CallbackQuery, ChatAction

@client.on_event(CallbackQuery)
async def button(event):
    if event.data_str == "confirm":
        await event.answer("done")
        await event.edit("confirmed ✅")

@client.on_event(ChatAction)
async def membership(event):
    if event.user_joined():
        await event.reply("welcome!")</code></pre>

<h2 id="pulling">کشیدن به‌جای فشار دادن</h2>

<p>وقتی حلقهٔ دستی می‌خواهید مفید است:</p>

<pre><code># raw frames
frame = await client.next_update(timeout=10)

async for frame in client.iter_updates():
    print(frame)

# typed events
event = await client.next_event(timeout=10)
async for event in client.iter_events():
    print(type(event).__name__)</code></pre>

<h2 id="lifecycle">اجرا</h2>

<pre><code># await a single coroutine after connecting
async def work(client):
    await client.send_message("me", "started")

await client.run(work)

# or block like Telethon
client.run_forever()</code></pre>

<div class="warn">
  <strong>خطای handlerها ایزوله است.</strong>
  <p>
    اگر handler exception بدهد، از طریق
    <code>logging.getLogger("balexyz.client")</code> لاگ می‌شود و به
    error handlerهای <code>Dispatcher</code> سپرده می‌شود که با امضای
    <code>(error, client)</code> صدا زده می‌شوند. اگر هیچ error handler ثبت
    نشده باشد، exception از taskِ آپدیت بیرون می‌زند. یکی اضافه کنید تا خبردار
    شوید:
  </p>
  <pre><code>client.dispatcher.add_error_handler(lambda error, client: print("failed:", error))</code></pre>
</div>
"""


# ----------------------------------------------------------------------
# 10. fsm
# ----------------------------------------------------------------------
FSM_FA = """
<h1>FSM و ماشین حالت</h1>
<p class="lead">
  یک ماشین حالت متناهی کوچک و بدون وابستگی برای گفتگوهای چندمرحله‌ای —
  ویزارد، آنبوردینگ، فرم‌ها.
</p>

<h2 id="concepts">سه قطعه</h2>

<div class="table-wrap">
<table>
<thead><tr><th>قطعه</th><th>نقش</th></tr></thead>
<tbody>
<tr><td><code>StatesGroup</code></td><td>حالت‌ها را به‌صورت attribute کلاس اعلام می‌کند</td></tr>
<tr><td><code>State</code></td><td>یک حالت نام‌دار درون یک گروه</td></tr>
<tr><td><code>FSMContext</code></td><td>حالت + دادهٔ آزاد برای هر کاربر، با پشتیبانی ذخیره‌ساز</td></tr>
</tbody>
</table>
</div>

<pre><code>from balexyz.fsm import State, StatesGroup


class Order(StatesGroup):
    waiting_item = State()
    waiting_address = State()
    confirm = State()</code></pre>

<h2 id="flow">یک ویزارد کامل</h2>

<pre><code>from balexyz import Client, filters
from balexyz.fsm import State, StatesGroup

client = Client("256049633:eyJ…")


class Order(StatesGroup):
    item = State()
    address = State()


@client.on_message(filters.command("order"))
async def begin(message):
    ctx = message.get_fsm_context()
    await ctx.set_state(Order.item)
    await message.reply("Which item?")


@client.on_message(filters.text)
async def step(message):
    ctx = message.get_fsm_context()
    state = await ctx.get_state()

    if state == Order.item.state:
        await ctx.update_data(item=message.text)
        await ctx.set_state(Order.address)
        await message.reply("Shipping address?")

    elif state == Order.address.state:
        await ctx.update_data(address=message.text)
        data = await ctx.get_data()
        await ctx.finish()
        await message.reply(f"Ordered {data['item']} to {data['address']}")</code></pre>

<h2 id="context">متدهای context</h2>

<div class="api">
  <div class="api-head"><span class="name">FSMContext</span> — set_state، get_state، set_data، get_data، update_data، clear</div>
  <div class="api-body">
    <dl>
      <dt>set_state(state)</dt><dd>ذخیرهٔ یک حالت (برای reset مقدار <code>None</code> بدهید)</dd>
      <dt>get_state()</dt><dd>رشتهٔ حالت فعلی، یا <code>None</code></dd>
      <dt>set_data(**kw)</dt><dd>جایگزینی کل داده</dd>
      <dt>get_data()</dt><dd>خواندن داده به‌صورت dict</dd>
      <dt>update_data(**kw)</dt><dd>ادغام کلیدها در داده</dd>
      <dt>clear()</dt><dd>بازنشانی هم حالت و هم داده</dd>
    </dl>
  </div>
</div>

<h2 id="storage">ذخیره‌ساز</h2>

<p>پیش‌فرض <code>MemoryStorage</code> است که با ری‌استارت از بین می‌رود. برای هر کار واقعی، ذخیره‌ساز خودتان را بیاورید:</p>

<pre><code>from balexyz.fsm import MemoryStorage

storage = MemoryStorage()

class RedisStorage:
    async def get_state(self, key): ...
    async def set_state(self, key, state): ...
    async def get_data(self, key): ...
    async def set_data(self, key, data): ...
    async def finish(self, key): ...</code></pre>

<div class="note">
  <strong>ذخیرهٔ حافظه‌ای برای یک پروسه کافی است.</strong>
  <p>
    اگر چند worker اجرا می‌کنید، هرکدام نمای مستقلی از گفتگو خواهند داشت.
    قبل از مقیاس‌پذیری، رابط پنج‌متدی بالا را با Redis یا Postgres پیاده کنید.
  </p>
</div>

<h2 id="caveat">دو چیز که باید مراقبشان باشید</h2>

<ul>
  <li><strong>همپوشانی فیلترها.</strong> یک handler فراگیر <code>filters.text</code> پیام <code>/order</code> را هم می‌بیند. با <code>if state is None: return</code> در ابتدای handler مرحله‌ای محافظت کنید.</li>
  <li><strong>گروه‌ها per-user هستند.</strong> کلید context از شناسهٔ فرستنده ساخته می‌شود، پس یک گفتگوی گروهی با ده نفر، ده گفتگوی مستقل نگه می‌دارد.</li>
</ul>
"""


# ----------------------------------------------------------------------
# 11. raw rpc
# ----------------------------------------------------------------------
RAW_RPC_FA = """
<h1>دریچهٔ فرار به RPC خام</h1>
<p class="lead">
  <strong>۸۳</strong> متد wrapper راحتی دارند. <strong>۶۰۰</strong> متد دیگر از
  طریق یک تابع در دسترس‌اند که همچنان کدگذاری تایپ‌شده و پاسخ پارس‌شده
  می‌دهد.
</p>

<h2 id="call">تابعی که لازم دارید</h2>

<div class="api">
  <div class="api-head"><span class="kw">async</span> <span class="name">call</span>(service, method, payload=None) → protobuf message</div>
  <div class="api-body">
    <p>
      نوع درخواست را پیدا می‌کند، از dict شما پر می‌کند، روی WebSocket چندگانه
      می‌فرستد و بعد پاسخ را به نوع پاسخ تبدیل می‌کند.
    </p>
    <pre><code>result = await client.call(
    "bale.poll.v1.Poll",
    "GetPollResults",
    {"pollId": 123},
)

print(result.describe())
print(dynamic.to_dict(result))</code></pre>
  </div>
</div>

<h2 id="discover">پیدا کردن متدی که لازم دارید</h2>

<pre><code># every pair, 683 of them
for pair in client.methods()[:5]:
    print(pair)

# substring search
print(client.find("poll"))
print(client.find("story"))

# the full signature
print(client.describe("bale.poll.v1.Poll", "CreatePoll"))</code></pre>

<p>یا از خط فرمان، بدون پایتون:</p>

<pre><code>bale-xyz search poll
bale-xyz methods -s bale.poll.v1.Poll
bale-xyz describe bale.story.v1.Story CreateStory</code></pre>

<h2 id="api-object">پروکسی‌های تایپ‌شده</h2>

<p><code>client.api</code> کمکی است که برای یک نام نقطه‌دار پروکسی سرویس برمی‌گرداند، تا به‌جای جفت رشته‌ها، دسترسی attribute و تکمیل خودکار در ادیتور داشته باشید:</p>

<pre><code>polls = client.api("bale.poll.v1.Poll")

print(polls.GetPollResults)                 # the proxy is introspectable
result = await polls.GetPollResults({"pollId": 123})</code></pre>

<p>پروکسی نام‌ها را بدون حساسیت به بزرگی/کوچکی حل می‌کند، پس <code>getpollresults</code> هم کار می‌کند. اما snake_case ترجمه <em>نمی‌شود</em> — برای وضوح از همان نگارش CamelCase دقیق استفاده کنید:</p>

<pre><code>await client.api("bale.users.v1.Users").GetMe({})</code></pre>

<h2 id="invoke">dict خام به‌جای پیام</h2>

<pre><code>data = await client.invoke("bale.users.v1.Users", "GetMe", {})
print(data["users"][0]["id"])      # plain snake_case dict</code></pre>

<h2 id="streaming">استریم</h2>

<pre><code>async for chunk in client.rpc_stream("bale.messaging.v2.Messaging", "SomeStreaming", {}):
    print(chunk)</code></pre>

<h2 id="encoding">کدگذاری دستی</h2>

<p>
  گاهی بایت‌ها را بدون اتصال می‌خواهید — برای تست، برای مقایسه با یک کپچر، یا
  برای ساخت fixture:
</p>

<pre><code>from balexyz import dynamic

raw = dynamic.encode("bale.meet.v1.Meet", "GenerateCallLink", {"isPublic": True})
print(raw.hex())          # 0801

back = dynamic.decode("bale.meet.v1.Meet", "GenerateCallLink", bytes.fromhex("0801"))
print(dynamic.to_dict(back))   # {"is_public": True}</code></pre>

<div class="table-wrap">
<table>
<thead><tr><th>کمکی</th><th>کاربرد</th></tr></thead>
<tbody>
<tr><td><code>dynamic.encode(service, method, dict)</code></td><td>پیام درخواست ← بایت</td></tr>
<tr><td><code>dynamic.decode(service, method, bytes)</code></td><td>بایت ← پیام درخواست</td></tr>
<tr><td><code>dynamic.request_type(service, method)</code></td><td>کلاس پیام تولیدشده</td></tr>
<tr><td><code>dynamic.response_type(service, method)</code></td><td>همین برای پاسخ</td></tr>
<tr><td><code>dynamic.describe(service, method)</code></td><td>امضای خوانا</td></tr>
<tr><td><code>dynamic.to_dict(message)</code></td><td>پیام ← dict با snake_case</td></tr>
<tr><td><code>dynamic.named_type("request.Metadata")</code></td><td>نوع‌های پوشش با نام</td></tr>
</tbody>
</table>
</div>

<h2 id="errors">مدیریت خطاهای RPC</h2>

<pre><code>from balexyz import RpcError, FloodWait

try:
    await client.call("bale.groups.v1.Groups", "GetGroup", {"groupId": 1})
except FloodWait as exc:
    await asyncio.sleep(exc.seconds)
except RpcError as exc:
    print(exc.code, exc.message, exc.reason)</code></pre>

<h2 id="credentials">مقادیری که سرور می‌دهد</h2>

<p>
  بعضی پیلودها به <code>access_hash</code> یا <code>fileId</code> نیاز دارند که
  فقط سرور آن‌ها را می‌داند. اول موجودیت را بگیرید، بعد فیلدهایش را دوباره
  استفاده کنید:
</p>

<pre><code>chat = await client.get_group_info("987654321|2")
peer = {"id": chat["group"]["id"], "type": 2,
        "accessHash": chat["group"].get("accessHash", 0)}</code></pre>
"""


# ----------------------------------------------------------------------
API_CLIENT_FA = """
<h1>مرجع کلاینت</h1>
<p class="lead">
  یک کلاس، ۸۴ عضو عمومی. بر اساس کار گروه‌بندی شده تا بدون اسکرول کردن یک فایل
  ۱٬۳۰۰ خطی، چیزی که می‌خواهید را پیدا کنید.
</p>

<h2 id="constructor">سازنده</h2>

<div class="api">
  <div class="api-head"><span class="name">Client</span>(credential=None, *, timeout=30.0, session_dir="sessions", session_name=None, device_title="bale xyz", websocket_uri="wss://next-ws.bale.ai/ws/", origin="https://web.bale.ai", auto_connect=False, bot_token=None, bot_api_url="https://tapi.bale.ai", phone_prompt=None, code_prompt=None, password_prompt=None, name_prompt=None)</div>
  <div class="api-body">
    <dl>
      <dt>credential</dt><dd>رشته نشست (<code>id:jwt</code>)، شماره تلفن، یا توکن ربات — خودکار تشخیص داده می‌شود</dd>
      <dt>timeout</dt><dd>ثانیه؛ روی RPCها، سوکت و HTTP اعمال می‌شود</dd>
      <dt>session_dir</dt><dd>محل ذخیره نشست‌ها؛ <code>""</code> ذخیره‌سازی را غیرفعال می‌کند</dd>
      <dt>session_name</dt><dd>نام فایل داخل <code>session_dir</code></dd>
      <dt>device_title</dt><dd>در فهرست نشست‌های فعال بله نمایش داده می‌شود</dd>
      <dt>websocket_uri</dt><dd>جایگزینی آدرس RPC</dd>
      <dt>origin</dt><dd>هدر <code>Origin</code> که با دست‌دهی فرستاده می‌شود</dd>
      <dt>auto_connect</dt><dd>اتصال هنگام ساخت (مسدودکننده؛ <code>await start()</code> ترجیح دارد)</dd>
      <dt>bot_token</dt><dd>حالت صریح ربات، با نادیده گرفتن <code>credential</code></dd>
      <dt>bot_api_url</dt><dd>آدرس پایه Bot API</dd>
      <dt>phone_prompt / code_prompt / password_prompt / name_prompt</dt><dd>توابع همگام یا ناهمگام که مقادیر احراز هویت تعاملی را تأمین می‌کنند</dd>
    </dl>
  </div>
</div>

<pre><code>client = Client(
    "256049633:eyJ…",
    timeout=45,
    session_dir="",          # موقت
    device_title="my bot runner",
)</code></pre>

<h2 id="lifecycle">چرخه عمر</h2>

<div class="table-wrap">
<table>
<thead><tr><th>عضو</th><th>ناهمگام</th><th>کار</th></tr></thead>
<tbody>
<tr><td><code>start()</code></td><td>✔</td><td>در صورت نیاز احراز هویت، باز کردن سوکت، بارگذاری <code>me</code>. <code>self</code> را برمی‌گرداند.</td></tr>
<tr><td><code>connect()</code></td><td>✔</td><td>همان کار ولی <code>None</code> برمی‌گرداند</td></tr>
<tr><td><code>close()</code></td><td>✔</td><td>بستن سوکت، کلاینت gRPC و نشست Bot API. خودتوان (idempotent).</td></tr>
<tr><td><code>__aenter__ / __aexit__</code></td><td>✔</td><td><code>async with Client(...)</code> را ممکن می‌کند</td></tr>
<tr><td><code>run(task=None)</code></td><td>✔</td><td>اتصال، در صورت نیاز انتظار برای یک کوروتین، سپس توقف</td></tr>
<tr><td><code>run_forever()</code></td><td>—</td><td>نقطه ورود مسدودکننده (حلقه خودش را می‌سازد)</td></tr>
<tr><td><code>connected</code></td><td>—</td><td><code>bool</code></td></tr>
</tbody>
</table>
</div>

<h2 id="state">وضعیت</h2>

<div class="table-wrap">
<table>
<thead><tr><th>ویژگی</th><th>نوع</th></tr></thead>
<tbody>
<tr><td><code>user_id</code></td><td><code>int | None</code></td></tr>
<tr><td><code>me</code></td><td><code>dict</code> — پاسخ <code>GetMe</code></td></tr>
<tr><td><code>is_user</code> / <code>is_bot</code></td><td><code>bool</code></td></tr>
<tr><td><code>session</code></td><td><code>Session | None</code></td></tr>
<tr><td><code>bot</code></td><td><code>BotApi | None</code></td></tr>
<tr><td><code>dispatcher</code></td><td><code>Dispatcher</code></td></tr>
<tr><td><code>rpc</code></td><td><code>RpcClient</code> (پس از اتصال)</td></tr>
</tbody>
</table>
</div>

<pre><code>token = await client.export_session()      # "256049633:eyJ…"</code></pre>

<h2 id="messaging-api">پیام‌رسانی</h2>

<div class="table-wrap">
<table>
<thead><tr><th>متد</th><th>امضا</th></tr></thead>
<tbody>
<tr><td><code>send_message</code></td><td>(chat_id, text, *, reply_to=None, silent=False, edit=False)</td></tr>
<tr><td><code>edit_message</code></td><td>(chat_id, message_id, text)</td></tr>
<tr><td><code>delete_messages</code></td><td>(chat_id, message_ids, *, revoke=True)</td></tr>
<tr><td><code>send_typing</code></td><td>(chat_id, action="typing")</td></tr>
<tr><td><code>get_chat</code></td><td>(chat_id) → dict</td></tr>
<tr><td><code>get_history</code></td><td>(chat_id, *, limit=50, before=None)</td></tr>
<tr><td><code>get_dialogs</code></td><td>(*, limit=100)</td></tr>
<tr><td><code>get_me</code></td><td>() → dict</td></tr>
</tbody>
</table>
</div>

<h2 id="media-api">فایل‌ها و رسانه</h2>

<div class="table-wrap">
<table>
<thead><tr><th>متد</th><th>امضا</th></tr></thead>
<tbody>
<tr><td><code>upload_file</code></td><td>(path=None, *, data=None, name=None, mime_type=…, chat_id=None, kind="document", chunk_size=0, put=True)</td></tr>
<tr><td><code>send_file</code></td><td>(chat_id, path=None, *, data=None, name=None, mime_type=…, caption=None, kind="document", width=0, height=0, duration=0, reply_to=None, silent=False)</td></tr>
<tr><td><code>send_photo</code></td><td>(chat_id, photo, *, caption=None, **kwargs)</td></tr>
<tr><td><code>send_video</code></td><td>(chat_id, video, *, caption=None, **kwargs)</td></tr>
<tr><td><code>send_voice</code></td><td>(chat_id, voice, *, caption=None, **kwargs)</td></tr>
<tr><td><code>send_audio</code></td><td>(chat_id, audio, *, caption=None, **kwargs)</td></tr>
<tr><td><code>send_document</code></td><td>(chat_id, document, *, caption=None, name=None, mime_type=…)</td></tr>
<tr><td><code>download_file</code></td><td>(file_id, *, ciphertext=False) → bytes</td></tr>
<tr><td><code>get_file_url</code></td><td>(file_id, *, ciphertext=False) → str | None</td></tr>
<tr><td><code>get_upload_limits</code></td><td>() → dict</td></tr>
</tbody>
</table>
</div>

<h2 id="chats-api">گفتگوها، گروه‌ها، کاربران</h2>

<pre><code>create_group(title, members=())
get_group_info(chat_id)
add_group_member(chat_id, user)
remove_group_member(chat_id, user)
search_users(query, *, limit=20)
search_messages(chat_id, query, *, limit=20)
resolve_username(username)</code></pre>

<h2 id="meet-api">کنفرانس‌ها و میت</h2>

<div class="table-wrap">
<table>
<thead><tr><th>گروه</th><th>متدها</th></tr></thead>
<tbody>
<tr><td>ساخت</td><td><code>create_meet_link</code>, <code>create_conference</code>, <code>start_call</code>, <code>generate_call_link</code>, <code>set_call_link_title</code></td></tr>
<tr><td>ورود</td><td><code>join_conference</code>, <code>join_call</code>, <code>leave_call</code>, <code>accept_call</code>, <code>receive_call</code>, <code>discard_call</code>, <code>ask_to_join_call</code>, <code>answer_join_request</code></td></tr>
<tr><td>مدیریت</td><td><code>mute_participant</code>, <code>remove_from_call</code>, <code>raise_hand</code>, <code>lower_hand</code>, <code>take_call_action</code>, <code>send_call_reaction</code>, <code>update_call_layout</code>, <code>invite_to_call</code></td></tr>
<tr><td>ضبط / پخش</td><td><code>start_call_recording</code>, <code>stop_call_recording</code>, <code>start_call_stream</code>, <code>delete_call_stream</code></td></tr>
<tr><td>بازبینی</td><td><code>get_call</code>, <code>get_call_state</code>, <code>get_ongoing_calls</code>, <code>get_call_logs</code>, <code>delete_call_logs</code>, <code>get_call_link_details</code>, <code>submit_call_feedback</code>, <code>send_call_fanoos_event</code></td></tr>
</tbody>
</table>
</div>

<p><a href="conferences.html">راهنمای کامل با مثال ←</a></p>

<h2 id="events-api">رویدادها</h2>

<pre><code>on_message(filter=None)          # دکوراتور → Message
on_event(*event_classes)         # دکوراتور
on_update(handler)               # فریم‌های dict خام

await next_update(timeout=None)
client.iter_updates()            # ژنراتور ناهمگام
await next_event(timeout=None)
client.iter_events()             # ژنراتور ناهمگام</code></pre>

<h2 id="rpc-api">لایه RPC</h2>

<pre><code>await call(service, method, payload=None)     # → پیام protobuf
await invoke(service, method, payload=None)   # → dict با snake_case
client.api(service)                           # → پروکسی ویژگی
client.rpc_stream(service, method, payload)   # ژنراتور ناهمگام
await bot_call(method, **params)              # عبور مستقیم به Bot API

methods()                                     # list[str] از 683 جفت
find(term)                                    # تطابق‌های list[str]
describe(service, method)                     # امضای str</code></pre>

<h2 id="full-list">همه چیز، به ترتیب حروف الفبا</h2>
<p><code>accept_call</code>, <code>add_group_member</code>, <code>answer_join_request</code>, <code>api</code>, <code>ask_to_join_call</code>, <code>bot</code>, <code>bot_call</code>, <code>call</code>, <code>close</code>, <code>connect</code>, <code>connected</code>, <code>create_conference</code>, <code>create_group</code>, <code>create_meet_link</code>, <code>delete_call_logs</code>, <code>delete_call_stream</code>, <code>delete_messages</code>, <code>describe</code>, <code>discard_call</code>, <code>download_file</code>, <code>export_session</code>, <code>find</code>, <code>generate_call_link</code>, <code>get_call</code>, <code>get_call_link_details</code>, <code>get_call_logs</code>, <code>get_call_state</code>, <code>get_chat</code>, <code>get_dialogs</code>, <code>get_file_url</code>, <code>get_group_info</code>, <code>get_history</code>, <code>get_me</code>, <code>get_ongoing_calls</code>, <code>get_upload_limits</code>, <code>invite_to_call</code>, <code>invoke</code>, <code>is_bot</code>, <code>is_user</code>, <code>iter_events</code>, <code>iter_updates</code>, <code>join_call</code>, <code>join_conference</code>, <code>leave_call</code>, <code>lower_hand</code>, <code>methods</code>, <code>mute_participant</code>, <code>next_event</code>, <code>next_update</code>, <code>on_event</code>, <code>on_message</code>, <code>on_update</code>, <code>raise_hand</code>, <code>receive_call</code>, <code>remove_from_call</code>, <code>remove_group_member</code>, <code>resolve_username</code>, <code>rpc_stream</code>, <code>run</code>, <code>run_forever</code>, <code>search_messages</code>, <code>search_users</code>, <code>send_audio</code>, <code>send_call_fanoos_event</code>, <code>send_call_reaction</code>, <code>send_document</code>, <code>send_file</code>, <code>send_message</code>, <code>send_photo</code>, <code>send_typing</code>, <code>send_video</code>, <code>send_voice</code>, <code>session</code>, <code>set_call_link_title</code>, <code>start</code>, <code>start_call</code>, <code>start_call_recording</code>, <code>start_call_stream</code>, <code>stop_call_recording</code>, <code>submit_call_feedback</code>, <code>take_call_action</code>, <code>update_call_layout</code>, <code>upload_file</code>.
"""


# ----------------------------------------------------------------------
API_TYPES_FA = """
<h1>تایپ‌ها و مدل‌ها</h1>
<p class="lead">
  پوشش‌های نازک و خوانا روی dictهای رمزگشایی‌شده پروتکل. هر کدام بار خام را در
  <code>.raw</code> نگه می‌دارد، پس هیچ چیزی از دست نمی‌رود.
</p>

<h2 id="message">Message</h2>

<p>۵۷ عضو عمومی. آن‌هایی که واقعاً استفاده می‌کنید:</p>

<div class="table-wrap">
<table>
<thead><tr><th>عضو</th><th>برمی‌گرداند</th></tr></thead>
<tbody>
<tr><td><code>id</code> / <code>message_id</code></td><td>شناسه پیام</td></tr>
<tr><td><code>text</code></td><td>متن ساده یا <code>""</code></td></tr>
<tr><td><code>content</code></td><td>بدنه ساخت‌یافته به شکل dict</td></tr>
<tr><td><code>chat</code> / <code>chat_id</code></td><td>گفتگو</td></tr>
<tr><td><code>from_user</code> / <code>sender</code> / <code>sender_id</code></td><td>نویسنده</td></tr>
<tr><td><code>is_outgoing</code> / <code>is_incoming</code></td><td>جهت</td></tr>
<tr><td><code>is_reply</code> / <code>reply_to_message</code></td><td>نقل‌قول</td></tr>
<tr><td><code>photo</code>, <code>document</code>, <code>video</code>, <code>voice</code>, <code>audio</code>, <code>sticker</code>, <code>location</code>, <code>contact</code>, <code>poll</code></td><td>دسترسی‌دهنده‌های تایپ‌دار رسانه یا <code>None</code></td></tr>
<tr><td><code>media</code></td><td>هر رسانه‌ای که پیام همراه دارد</td></tr>
<tr><td><code>buttons</code></td><td>ردیف‌های کیبورد درون‌خطی</td></tr>
<tr><td><code>command</code> / <code>command_args</code></td><td><code>"/start"</code>, <code>"foo bar"</code></td></tr>
<tr><td><code>matches</code></td><td>گروه‌های regex وقتی فیلتر الگو تطبیق داده باشد</td></tr>
<tr><td><code>reply_to_message_id</code></td><td>int</td></tr>
</tbody>
</table>
</div>

<pre><code>print(message.text)
print(message.is_outgoing)
print(message.command, message.command_args)
print(message.photo.width if message.photo else None)</code></pre>

<h3 id="message-actions">اکشن‌ها</h3>

<div class="table-wrap">
<table>
<thead><tr><th>متد</th><th>کار</th></tr></thead>
<tbody>
<tr><td><code>answer(text)</code> / <code>reply(text)</code></td><td>پاسخ در همان گفتگو</td></tr>
<tr><td><code>reply_photo</code>, <code>reply_document</code>, <code>reply_voice</code>, <code>reply_video</code>, <code>reply_audio</code>, <code>reply_sticker</code></td><td>پاسخ با رسانه</td></tr>
<tr><td><code>edit_text(text)</code></td><td>ویرایش در جای خود</td></tr>
<tr><td><code>delete()</code></td><td>حذف برای همه</td></tr>
<tr><td><code>forward(to_peer)</code> / <code>copy(to_peer)</code></td><td>هدایت با یا بدون سرصفحه ارجاع</td></tr>
<tr><td><code>react(emoji)</code> / <code>remove_reaction()</code></td><td>واکنش‌ها</td></tr>
<tr><td><code>pin()</code> / <code>unpin()</code> / <code>unpin_all()</code></td><td>سنجاق کردن</td></tr>
<tr><td><code>seen()</code></td><td>علامت‌گذاری به عنوان خوانده‌شده</td></tr>
<tr><td><code>download(path=None)</code></td><td>ذخیره فایل پیوست</td></tr>
<tr><td><code>click(button)</code></td><td>فعال‌سازی یک دکمه درون‌خطی</td></tr>
<tr><td><code>load_history</code>, <code>clear_chat</code>, <code>delete_chat</code></td><td>عملیات سطح گفتگو</td></tr>
<tr><td><code>report(reason)</code> / <code>get_fsm_context()</code></td><td>گزارش دادن، دسترسی به FSM</td></tr>
</tbody>
</table>
</div>

<h2 id="user">User</h2>

<pre><code>user.full_name
user.first_name / user.last_name
user.phone
user.mention()          # "@username" یا یک نام نمایشی
user.is_self
await user.send_message("hi")
await user.block()
await user.unblock()</code></pre>

<h2 id="chat">Chat</h2>

<pre><code>chat.id                  # رشته کامل peer
chat.title / chat.full_name
chat.is_private / is_group / is_channel
chat.mention()
await chat.send("hi")
await chat.send_photo(...)
await chat.send_action("typing")
await chat.load_history(limit=50)
await chat.leave()</code></pre>

<h2 id="dialog">Dialog و DialogsList</h2>

<pre><code>dialogs = await client.get_dialogs()
item = dialogs.find_by_id("987654321|2")
item = dialogs.find_by_username("bale_team")
print(item.title)</code></pre>

<h2 id="media">Media</h2>

<pre><code>if message.photo:
    print(message.photo.width, message.photo.height)
    await message.photo.download("/tmp/out.jpg")</code></pre>

<h2 id="peer">Peer</h2>

<pre><code>from balexyz import Peer

peer = Peer.parse("987654321|2")
peer.kind          # "group"
peer.is_group      # True
peer.to_dict()     # {"id": 987654321, "type": 2}</code></pre>

<h2 id="keyboards">کیبوردها</h2>

<pre><code>from balexyz.keyboards import InlineKeyboardMarkup, InlineKeyboardButton

keyboard = InlineKeyboardMarkup()
keyboard.add(InlineKeyboardButton("تأیید", callback_data="ok"))
keyboard.add(InlineKeyboardButton("مستندات", url="https://example.com"))
keyboard.row(
    InlineKeyboardButton("1", callback_data="1"),
    InlineKeyboardButton("2", callback_data="2"),
)

doc = keyboard.to_dict()</code></pre>

<h2 id="serialization">سریال‌سازی</h2>

<p>همه مدل‌ها از <code>Serializable</code> ارث می‌برند:</p>

<pre><code>message.to_dict()
message.as_dict()      # معادل
message.to_json()
message.as_json()</code></pre>
"""


# ----------------------------------------------------------------------
API_PROTOCOL_FA = """
<h1>ایندکس پروتکل</h1>
<p class="lead">
  قلب کتابخانه: ۶۸۳ نوع درخواست و ۶۸۳ نوع پاسخ که در زمان import از یک توصیف
  JSON ساخته می‌شوند. بدون <code>protoc</code>، بدون کد پایتون تولیدشده که در
  مخزن commit شود.
</p>

<h2 id="shape">ایندکس چه چیزی دارد</h2>

<pre><code>{
  "release": "web@5.5.1+169491",
  "services": {
    "bale.meet.v1.Meet": {
      "StartGroupCall": {
        "req": "m77108_local_3a9",
        "res": "m77108_local_3aP",
        "fields": [ ... ]
      }
    }
  },
  "codecs": { ... 1960 wire definitions ... },
  "aliases": { ... },
  "scalars": { ... }
}</code></pre>

<div class="table-wrap">
<table>
<thead><tr><th>کلید</th><th>معنی</th></tr></thead>
<tbody>
<tr><td><code>release</code></td><td>نسخه وب که توصیف از آن استخراج شده</td></tr>
<tr><td><code>services</code></td><td>۵۲ سرویس → متد → شناسه نوع درخواست/پاسخ</td></tr>
<tr><td><code>codecs</code></td><td>۱٬۹۶۰ تعریف پیام با شماره و نوع فیلدها</td></tr>
<tr><td><code>aliases</code></td><td>نام‌های جایگزین سرویس که در باندل‌های مختلف دیده شده</td></tr>
<tr><td><code>scalars</code></td><td>فراداده انواع اولیه</td></tr>
</tbody>
</table>
</div>

<h2 id="builder">یک تایپ چطور ساخته می‌شود</h2>

<ol class="steps">
<li><strong>مرتب‌سازی توپولوژیک.</strong> گراف وابستگی ماژول یک DAG است (با بررسی SCC اثبات شده — بدون چرخه). تایپ‌ها به ترتیب وابستگی ثبت می‌شوند.</li>
<li><strong>یک بار ثبت.</strong> <code>AddSerializedFile</code> آرام فایل دوم با نام یکسان را <em>نادیده می‌گیرد</em>. بیلدهای اولیه به همین دلیل در عمق ۳ گیر می‌کردند؛ ترتیب‌دهی مشکل را حل کرد.</li>
<li><strong>حل ارجاع‌ها.</strong> هر فیلد به تایپ تولیدشده دیگری اشاره می‌کند، پس پیام‌های تودرتو پیام واقعی هستند، نه بایت خام.</li>
</ol>

<div class="success">
  <strong>نتیجه.</strong>
  <p>
    ۵٬۵۲۰ فیلد تایپ‌دار، ۱٬۹۶۰ کدک، و همه ۶۸۳ جفت درخواست/پاسخ در حدود
    <strong>0.08 s</strong> ساخته می‌شوند. تنها ۳۰ فیلد به شکل
    <code>bytes</code> خام می‌مانند — و آن‌ها واقعاً در پروتکل <code>bytes</code>
    هستند.
  </p>
</div>

<h2 id="inspect">بازبینی ایندکس</h2>

<pre><code>from balexyz import dynamic

level = dynamic.INDEX

len(level.services)             # 52
len(level.all_methods())        # 683

level.method_names("bale.meet.v1.Meet")     # 30 نام، مرتب‌شده
level.search("story")                       # [(service, method), ...]
level.canonical("Meet")                     # حل نام مستعار</code></pre>

<h2 id="types">گرفتن کلاس‌های پیام</h2>

<pre><code>Request = dynamic.request_type("bale.meet.v1.Meet", "StartGroupCall")
Response = dynamic.response_type("bale.meet.v1.Meet", "StartGroupCall")

for field in Request.DESCRIPTOR.fields:
    print(field.number, field.name, field.type)

req = Request()
req.video = False
req.mode = 2
print(req.SerializeToString().hex())</code></pre>

<h2 id="describe">امضاها</h2>

<pre><code>print(dynamic.describe("bale.meet.v1.Meet", "StartGroupCall"))</code></pre>

<pre><code>bale.meet.v1.Meet.StartGroupCall(peer: message, randomId: int64, video: bool,
  mode: int32, invitees: list[message])
  -> {groupCall: message, seq: int32}</code></pre>

<h2 id="naming">ماجرای camelCase</h2>

<div class="warn">
  <strong>نام فیلدها در descriptor به شکل camelCase است.</strong>
  <p>
    از AST وب‌پک می‌آیند، پس <code>groupCall</code> است نه
    <code>group_call</code>. هر چیزی که به پایتون می‌رسد نرمال‌سازی می‌شود:
    dictهایی که از <code>to_dict()</code> و <code>invoke()</code> و هر متد
    سطح‌بالا می‌گیرید در <em>همه</em> سطوح تودرتو از snake_case استفاده می‌کنند.
    وقتی payload می‌سازید می‌توانید هر دو شکل را بنویسید —
    <code>_fill</code> هر دو را امتحان می‌کند.
  </p>
</div>

<pre><code>m = dynamic.response_type("bale.meet.v1.Meet", "GenerateCallLink")()
from balexyz.dynamic import _fill
_fill(m, {"group_call": {"id": 1, "link": "x"}, "link_expiration_period": 10800})

dynamic.to_dict(m)
# {"group_call": {"id": 1, "link": "x"}, "link_expiration_period": 10800}</code></pre>

<h2 id="rebuild">بازسازی ایندکس</h2>

<p>وقتی بله نسخه وب جدیدی منتشر می‌کند:</p>

<pre><code>python scripts/build_protocol_index.py</code></pre>

<p>
  این اسکریپت <code>src/balexyz/proto/protocol.json</code> (توصیف بالادستی) را
  می‌خواند و <code>index.json</code> به‌همراه ماژول‌های proto فشرده را تولید
  می‌کند. سپس بررسی کنید که چیزی خراب نشده باشد:
</p>

<pre><code>python -m pytest tests/ -q
bale-xyz info</code></pre>

<div class="note">
  <strong>چرا اصلاً نسخه را pin کنیم؟</strong>
  <p>
    ایندکس پروتکلی که بی‌صدا منحرف شود شماره فیلدهای غلط تولید می‌کند که
    payloadهای باینری را به شکلی خراب می‌کند که شبیه باگ سرور به نظر می‌رسد.
    pin کردن یعنی عدم تطابق با صدای بلند شکست می‌خورد — به شکل یک RPC با خطای
    <code>UNIMPLEMENTED</code>.
  </p>
</div>
"""


# ----------------------------------------------------------------------
ENUMS_FA = """
<h1>Enums و خطاها</h1>
<p class="lead">واژگان کوچک کتابخانه — و اینکه خطاها چطور ظاهر می‌شوند.</p>

<h2 id="callmode">CallMode</h2>

<div class="table-wrap">
<table>
<thead><tr><th>نام</th><th>مقدار</th><th>معنی</th></tr></thead>
<tbody>
<tr><td><code>CallMode.GROUP</code></td><td>2</td><td>کنفرانس وابسته به یک گفتگو</td></tr>
<tr><td><code>CallMode.MULTI_PEER</code></td><td>3</td><td>اتاق مبتنی بر لینک</td></tr>
<tr><td><code>CallMode.LIVE</code></td><td>4</td><td>پخش زنده</td></tr>
</tbody>
</table>
</div>

<h2 id="recordquality">CallRecordQuality</h2>

<p>توسط <code>start_call_recording(quality=…)</code> به صورت نام یا int خام پذیرفته می‌شود.</p>

<h2 id="chattype">ChatType</h2>

<div class="table-wrap">
<table>
<thead><tr><th>نام</th><th>مقدار</th><th>کمکی‌ها</th></tr></thead>
<tbody>
<tr><td><code>ChatType.USER</code></td><td>1</td><td><code>is_private</code></td></tr>
<tr><td><code>ChatType.GROUP</code></td><td>2</td><td><code>is_group</code></td></tr>
<tr><td><code>ChatType.CHANNEL</code></td><td>3</td><td><code>is_channel</code></td></tr>
<tr><td><code>ChatType.BOT</code></td><td>4</td><td>—</td></tr>
<tr><td><code>ChatType.SUPERGROUP</code></td><td>5</td><td><code>is_group</code></td></tr>
<tr><td><code>ChatType.THREAD</code></td><td>6</td><td>—</td></tr>
</tbody>
</table>
</div>

<h2 id="chataction">ChatAction</h2>

<p>نشانگرهای سبک "در حال تایپ": <code>typing</code>, <code>uploading_photo</code>, <code>recording_video</code> و مانند آن.</p>

<h2 id="errors">سلسله‌مراتب استثناها</h2>

<pre><code>BaleError                     # پایه همه چیز
├── ClientStateError          # استفاده پیش از اتصال، یا بدون نشست
├── SessionError              # استخراج رشته نشست / کوکی شکست خورد
├── TransportError            # لایه سوکت یا HTTP شکست خورد
└── RpcError                  # سرور "نه" گفت
    ├── AuthError             # ورود رد شد
    └── FloodWait             # محدودیت نرخ (دارای .seconds)

BotApiError                   # جدا: tapi.bale.ai مقدار ok=false برگرداند</code></pre>

<div class="table-wrap">
<table>
<thead><tr><th>استثنا</th><th>ویژگی‌ها</th><th>علت معمول</th></tr></thead>
<tbody>
<tr><td><code>RpcError</code></td><td><code>code</code>, <code>message</code>, <code>reason</code>, <code>details</code></td><td>هر خطای سطح برنامه</td></tr>
<tr><td><code>AuthError</code></td><td>همان‌ها، به‌علاوه مرحله احراز هویت</td><td>کد اشتباه، نشست منقضی، نبود JWT در پاسخ</td></tr>
<tr><td><code>FloodWait</code></td><td><code>seconds</code></td><td>درخواست بیش از حد — صبر کنید و دوباره تلاش کنید</td></tr>
<tr><td><code>BotApiError</code></td><td><code>code</code>, <code>description</code>, <code>method</code></td><td>پاسخ <code>ok: false</code> از Bot API</td></tr>
<tr><td><code>ClientStateError</code></td><td>—</td><td>فراخوانی RPC پیش از <code>start()</code></td></tr>
</tbody>
</table>
</div>

<h2 id="catching">گرفتن درست خطا</h2>

<pre><code>from balexyz import BaleError, FloodWait, RpcError

try:
    await client.send_message("987654321|1", "hi")
except FloodWait as exc:
    await asyncio.sleep(exc.seconds)
    await client.send_message("987654321|1", "hi")
except RpcError as exc:
    log.warning("rpc failed: code=%s reason=%s", exc.code, exc.reason)
except BaleError:
    log.exception("transport or state problem")</code></pre>

<div class="tip">
  <strong>ترتیب مهم است.</strong>
  <p>
    <code>FloodWait</code> و <code>AuthError</code> هر دو زیرکلاس
    <code>RpcError</code> هستند، پس اول خاص‌ها را بگیرید. گرفتن فقط
    <code>BaleError</code> اشتباهات برنامه‌نویسی مثل استفاده از کلاینت بسته‌شده
    را هم می‌بلعد.
  </p>
</div>
"""


# ----------------------------------------------------------------------
CLI_FA = """
<h1>خط فرمان</h1>
<p class="lead">
  یک کاوشگر فقط‌خواندنی برای پروتکل که همراه پکیج نصب می‌شود. بدون اعتبارنامه،
  بدون شبکه.
</p>

<h2 id="commands">دستورها</h2>

<div class="table-wrap">
<table>
<thead><tr><th>دستور</th><th>خروجی</th></tr></thead>
<tbody>
<tr><td><code>bale-xyz info</code></td><td>نسخه، تعداد سرویس و متد، نسخه ایندکس</td></tr>
<tr><td><code>bale-xyz services</code></td><td>هر سرویس با تعداد متد، نزولی</td></tr>
<tr><td><code>bale-xyz services --json</code></td><td>همان، به شکل JSON</td></tr>
<tr><td><code>bale-xyz methods</code></td><td>همه ۶۸۳ جفت <code>service.method</code></td></tr>
<tr><td><code>bale-xyz methods -s SERVICE</code></td><td>فقط یک سرویس</td></tr>
<tr><td><code>bale-xyz search TERM…</code></td><td>تطبیق زیررشته روی نام سرویس و متد</td></tr>
<tr><td><code>bale-xyz describe SERVICE METHOD</code></td><td>امضای درخواست/پاسخ</td></tr>
<tr><td><code>bale-xyz version</code></td><td>فقط رشته نسخه</td></tr>
</tbody>
</table>
</div>

<h2 id="examples">مثال‌ها</h2>

<pre><code>$ bale-xyz info
bale-xyz 1.0.0
  services        : 52
  RPC methods     : 683
  wire codecs     : 1960
  index release   : web@5.5.1+169491</code></pre>

<pre><code>$ bale-xyz services | head -5
 123  bale.advertisement.v1.Advertisement
  50  bale.groups.v1.Groups
  43  bale.messaging.v2.Messaging
  36  bale.users.v1.Users
  30  bale.kifpool.v1.Kifpool</code></pre>

<pre><code>$ bale-xyz methods -s bale.meet.v1.Meet
bale.meet.v1.Meet (30 methods)
  AcceptCall
  AnswerCallJoinRequest
  AskToJoinCall
  ...</code></pre>

<pre><code>$ bale-xyz describe bale.meet.v1.Meet StartGroupCall
bale.meet.v1.Meet.StartGroupCall(peer: message, randomId: int64, video: bool,
  mode: int32, invitees: list[message])
  -> {groupCall: message, seq: int32}</code></pre>

<pre><code>$ bale-xyz search upload
ai.bale.server.Files.GetNasimFileUploadResume
ai.bale.server.Files.GetNasimFileUploadUrl
ai.bale.server.Files.GetUploadLimits</code></pre>

<h2 id="python-m">بدون نقطه ورود</h2>

<p>همان کار به شکل ماژول هم کار می‌کند، اگر پوشه اسکریپت‌ها روی <code>PATH</code> نباشد:</p>

<pre><code>python -m balexyz info
python -m balexyz search story</code></pre>
"""


# ----------------------------------------------------------------------
PROTOCOL_FA = """
<h1>پروتکل انتقال</h1>
<p class="lead">
  آنچه واقعاً روی سوکت می‌رود. اگر در حال اشکال‌زدایی یک فریم هستید، یا می‌خواهید
  کلاینتی به زبان دیگر بنویسید، این صفحه را بخوانید.
</p>

<h2 id="topology">توپولوژی</h2>

<pre><code>RPC (protobuf over WebSocket)          Media (WebRTC)
wss://next-ws.bale.ai/ws/              wss://meet-&lt;node&gt;.ble.ir/rtc/v1
        │                                       │
        ├── handshake: access_token + headers   ├── access_token (LiveKit JWT)
        ├── request{index, service, method}     ├── join_request (SDP blob)
        └── response/update{index}              └── ICE, opus 48 kHz</code></pre>

<p>دو اتصال مستقل. سوکت RPC عضویت و وضعیت را مدیریت می‌کند؛ سوکت RTC صدا را حمل می‌کند.</p>

<h2 id="handshake">دست‌دهی WebSocket</h2>

<pre><code>GET /ws/ HTTP/1.1
Host: next-ws.bale.ai
Origin: https://web.bale.ai
Upgrade: websocket
Sec-WebSocket-Key: …
Sec-WebSocket-Protocol: next-ws
access-token: &lt;jwt&gt;</code></pre>

<p>توکن همان JWTی است که برای gRPC-web استفاده می‌شود. توکن ردشده اتصال را با کد <code>4401</code> می‌بندد — این سریع‌ترین راه تشخیص «نشست خراب» از «سرور خوابیده» است.</p>

<h2 id="envelope">پاکت</h2>

<p>هر فریم یک oneof از <code>request.Request</code> یا <code>response.Response</code> است:</p>

<pre><code>message Request {
  oneof body {
    WsRequest  ws_request;
    WsResponse ws_response;
    WsUpdate   ws_update;
    …
  }
}

message WsRequest {
  int32  index       = 1;   // انتخاب کلاینت، اکیداً صعودی
  string service_name= 2;
  string method      = 3;
  bytes  payload     = 4;   // خود پیام protobuf
  Metadata metadata  = 5;
}</code></pre>

<div class="table-wrap">
<table>
<thead><tr><th>فیلد</th><th>قاعده</th></tr></thead>
<tbody>
<tr><td><code>index</code></td><td>از ۱ شروع و افزایش می‌یابد. پاسخ‌ها همان را برمی‌گردانند، و یک سوکت همین‌طور فراخوانی‌های همزمان را سرو می‌کند.</td></tr>
<tr><td><code>service_name</code></td><td>کاملاً واجد شرایط، مثل <code>bale.meet.v1.Meet</code></td></tr>
<tr><td><code>payload</code></td><td>برای پاکت بایت مبهم؛ پس از رمزگشایی پیام واقعی</td></tr>
<tr><td><code>metadata</code></td><td>۱۲ <code>key_values</code>، همه <code>string_value</code> — پایین را ببینید</td></tr>
</tbody>
</table>
</div>

<h2 id="metadata">فراداده — فیلد به فیلد بررسی شده</h2>

<div class="danger">
  <strong>دو اشتباه اینجا اتصال را می‌شکند.</strong>
  <p>
    <code>browser_version</code> یک <em>string</em> است
    (<code>"158.0.0.0"</code>)، نه یک <code>fixed64</code>. و شش کلید
    <code>mt_*</code> به‌همراه <code>language</code> توسط بیلد فعلی الزامی هستند.
    نسخه‌های قبلی این کتابخانه نسخه را عدد فرستاده و آن کلیدها را حذف می‌کردند؛
    دست‌دهی باز می‌شد ولی سرور رفتار دیگری داشت.
  </p>
</div>

<div class="table-wrap">
<table>
<thead><tr><th>#</th><th>کلید</th><th>مقدار ثبت‌شده</th></tr></thead>
<tbody>
<tr><td>1</td><td><code>app_version</code></td><td><code>"189009"</code></td></tr>
<tr><td>2</td><td><code>browser_type</code></td><td><code>"1"</code></td></tr>
<tr><td>3</td><td><code>browser_version</code></td><td><code>"158.0.0.0"</code> ← رشته</td></tr>
<tr><td>4</td><td><code>os_type</code></td><td><code>"3"</code></td></tr>
<tr><td>5</td><td><code>session_id</code></td><td>میلی‌ثانیه epoch</td></tr>
<tr><td>6</td><td><code>language</code></td><td><code>"fa"</code></td></tr>
<tr><td>7–12</td><td><code>mt_*</code></td><td>نشانگرهای دستگاه/مرورگر</td></tr>
</tbody>
</table>
</div>

<p>ترتیب کلیدها حفظ می‌شود. <code>tests/test_meet_capture.py</code> برابری با بایت‌های ثبت‌شده را assert می‌کند.</p>

<h2 id="framing">یک فریم واقعی</h2>

<p>ساختن لینک جلسه با <code>{"isPublic": true}</code>:</p>

<pre><code>index        = 22
service_name = "bale.meet.v1.Meet"
method       = "GenerateCallLink"
payload      = 08 01            ← فیلد ۱ (bool) = true</code></pre>

<pre><code># بازتولید دقیق آن
dynamic.encode("bale.meet.v1.Meet", "GenerateCallLink", {"isPublic": True}).hex()
# '0801'</code></pre>

<h2 id="join-call">توالی ورود، از روی کپچر</h2>

<ol class="steps">
<li><strong><code>JoinGroupCall</code></strong> — <code>{callId, name:{text}}</code> → <code>{groupCall:{id, room, token}, states:[]}</code></li>
<li><strong><code>GetWssURL</code></strong> — <code>{callId}</code> → <code>{url:"wss://meet-gwbm5.ble.ir"}</code></li>
<li><strong>اتصال WebRTC</strong> — ادعاهای LiveKit JWT:</li>
</ol>

<pre><code>{
  "sub": "256049633",
  "name": "xyz",
  "iss": "APIVLFKgSeHLgRb",
  "metadata": "{\\"user_id\\":256049633,\\"name\\":\\"xyz\\"}",
  "video": {
    "room": "375ddee9-ee36-4b0b-b313-1abbb71bc48c",
    "roomJoin": true,
    "canPublish": true,
    "canSubscribe": true
  }
}</code></pre>

<h2 id="int64">int64 و شناسه نوزده‌رقمی</h2>

<div class="warn">
  <strong>شناسه‌های تماس اعداد صحیح علامت‌دار ۶۴ بیتی هستند.</strong>
  <p>
    <code>3989589941225409291</code> در int64 جا می‌شود ولی در int32 یا در عدد
    JS بدون احتیاط جا نمی‌شود. روی سیم یک varint است. <code>GenerateCallLink</code>
    آن را به شکل فیلد لخت می‌گیرد؛ <code>SetLinkTitle</code> آن را در
    <code>{value: …}</code> می‌پیچد. هر دو پشتیبانی و هر دو تست می‌شوند.
  </p>
</div>

<h2 id="grpc">gRPC-web</h2>

<p>قبل از باز شدن سوکت استفاده می‌شود: <code>StartPhoneAuth</code>, <code>ValidateCode</code>, آپلودها. فریم‌بندی درخواست gRPC-web استاندارد است — یک پیشوند ۵ بایتی (پرچم فشرده‌سازی + طول ۴ بایتی big-endian) و سپس پیام.</p>

<pre><code>Content-Type: application/grpc-web+proto
x-grpc-web: 1
x-user-agent: grpc-web-javascript/0.1</code></pre>

<p>پاسخ یک بدنه با طول پیشوندی است که بعد از آن یک فریم trailers حاوی <code>grpc-status</code> می‌آید.</p>
"""


# ----------------------------------------------------------------------
HAR_FA = """
<h1>صح‌سنجی HAR</h1>
<p class="lead">
  اینکه payloadهای کنفرانس چطور درست اثبات شدند — و اینکه چطور خودتان می‌توانید
  این اثبات را دوباره اجرا کنید.
</p>

<h2 id="method">روش</h2>

<p>
  یک نشست مرورگر در حین ساختن یک جلسه و ورود به آن در فایل <code>.har</code>
  ضبط شد. آن فایل شامل <strong>دو اتصال WebSocket</strong> و
  <strong>۱۰۵ فریم باینری</strong> base64 است. هر فریم با همان اسکیمای پاکتِ
  خود کتابخانه رمزگشایی شد، سپس هر درخواست از یک dict پایتون دوباره رمزگذاری و
  بایت‌به‌بایت مقایسه شد.
</p>

<pre><code>200 HTTP requests
105 WebSocket frames
 31 unique RPC calls</code></pre>

<h2 id="results">نتایج</h2>

<div class="table-wrap">
<table>
<thead><tr><th>متد</th><th>ثبت‌شده</th><th>بازرمزگذاری‌شده</th><th>تطابق</th></tr></thead>
<tbody>
<tr><td><code>GenerateCallLink</code></td><td><code>0801</code></td><td><code>0801</code></td><td><span class="badge ok">یکسان</span></td></tr>
<tr><td><code>GetWssURL</code></td><td><code>088b96d9f19eddf7ae37</code></td><td>همان</td><td><span class="badge ok">یکسان</span></td></tr>
<tr><td><code>JoinGroupCall</code></td><td><code>088b96d9f19eddf7ae3712050a0378797a</code></td><td>همان</td><td><span class="badge ok">یکسان</span></td></tr>
<tr><td><code>SetLinkTitle</code></td><td><code>0a08d8b2d8b3d8b2d8b3120a088b96d9f19eddf7ae37</code></td><td>همان</td><td><span class="badge ok">یکسان</span></td></tr>
<tr><td>فراداده (۱۲ کلید)</td><td>—</td><td>—</td><td><span class="badge ok">یکسان</span></td></tr>
</tbody>
</table>
</div>

<div class="note">
  <strong>نکته‌ای درباره <code>SetLinkTitle</code>.</strong>
  <p>
    <code>callId</code> آن در <code>{value: …}</code> پیچیده شده در حالی که
    مال <code>GenerateCallLink</code> لخت است. بایت‌های ثبت‌شده نشان می‌دهند
    کدام کدام است — نمونه خوبی از اینکه چرا مقایسه بایتی از خواندن مستندات بهتر
    است.
  </p>
</div>

<h2 id="bugs">سه باگ واقعی که کپچر آشکار کرد</h2>

<h3>۱. نوع <code>browser_version</code></h3>
<p>
  به شکل <code>fixed64</code> فرستاده می‌شد، باید <code>string</code> می‌بود.
  همچنین شش کلید <code>mt_*</code> و <code>language</code> کاملاً حذف شده بودند.
</p>

<h3>۲. حروف کلیدها قاطی</h3>
<p>
  <code>to_dict()</code> در سطح بالا camelCase و در عمق‌های پایین‌تر snake_case
  برمی‌گرداند. پیامد: <code>create_conference</code> دنبال
  <code>call["id"]</code> می‌گشت، آن را پیدا نمی‌کرد و تولید لینک را
  <em>بی‌صدا رد می‌کرد</em>. با نرمال‌سازی همه سطوح درست شد.
</p>

<h3>۳. <code>startMultiPeerCall</code> متد پروتکل نیست</h3>
<p>
  فقط در باندل JS وجود دارد. فراخوانی واقعی
  <code>StartGroupCall</code> با <code>mode=3</code> است.
</p>

<h2 id="reproduce">بازتولید بررسی‌ها</h2>

<pre><code>python -m pytest tests/test_meet_capture.py -v</code></pre>

<p>فیکسچر یک فایل JSON کوچک با هکس خام است، پس تست به شبکه و HAR نیازی ندارد:</p>

<pre><code>tests/data/meet_har.json</code></pre>

<pre><code>{
  "GenerateCallLink": {
    "wire": "0801",
    "payload": {"isPublic": true},
    "response": "…",
    "expect": {"link": "https://meet.bale.ai/i/zfqw-52pog-g5o5",
               "call_id": 3989589941225409291}
  },
  "metadata_keys": ["app_version", "browser_type", …]
}</code></pre>

<h2 id="yourself">گرفتن کپچر خودتان</h2>

<ol class="steps">
<li><code>web.bale.ai</code> را باز کنید، DevTools → Network، گزینه <em>Preserve log</em> را تیک بزنید.</li>
<li>یک جلسه بسازید، وارد شوید، خارج شوید.</li>
<li>روی فهرست درخواست‌ها راست‌کلیک → <em>Save all as HAR with content</em>.</li>
<li>فریم‌ها را رمزگشایی کنید و با <code>dynamic.encode(...)</code> مقایسه کنید.</li>
</ol>

<div class="warn">
  <strong>قبل از به اشتراک گذاشتن HAR آن را پاک‌سازی کنید.</strong>
  <p>
    کپچرها <code>access_token</code> JWT، شناسه کاربر، نام نمایشی و توکن اتاق
    LiveKit شما را دارند. پیش از چسباندن کپچر در یک issue آن‌ها را حذف کنید.
  </p>
</div>
"""


# ----------------------------------------------------------------------
LIMITATIONS_FA = """
<h1>محدودیت‌ها</h1>
<p class="lead">
  فهرست صادقانه. پیش از اینکه برای کار مهمی به این کتابخانه تکیه کنید، این را
  بخوانید.
</p>

<h2 id="untested">با حساب واقعی تست نشده</h2>

<div class="danger">
  <strong>مسیرهای احراز هویت‌شده از طریق ساختار تأیید شده‌اند، نه با یک نشست زنده.</strong>
  <p>
    در زمان توسعه دسترسی به حساب لاگین‌شده نبود. آنچه <em>اثبات شد</em>: دست‌دهی
    WebSocket به بله می‌رسد و برای توکن بد کد <code>4401</code> برمی‌گرداند،
    gRPC-web یک <code>transactionHash</code> واقعی برمی‌گرداند، و Bot API یک
    <code>401</code> واقعی می‌دهد. آنچه <em>اثبات نشد</em>: یک ورود کامل، تحویل
    واقعی یک پیام، یا دو کلاینت در یک تماس زنده.
  </p>
</div>

<p>اولین چیزهایی که با اعتبارنامه خودتان باید اجرا کنید:</p>

<pre><code>client = Client("256049633:eyJ…")
await client.start()                        # ۱. ورود کار می‌کند
print(await client.get_me())                # ۲. هویت
await client.send_message("me", "test")     # ۳. تحویل
print(await client.create_meet_link())      # ۴. جلسه‌ها
print(await client.get_ongoing_calls())     # ۵. تماس‌ها</code></pre>

<h2 id="coverage">پوشش wrapper‌ها</h2>

<div class="table-wrap">
<table>
<thead><tr><th>لایه</th><th>تعداد</th><th>وضعیت</th></tr></thead>
<tbody>
<tr><td>RPCهای پروتکل</td><td>683</td><td><span class="badge ok">کامل</span></td></tr>
<tr><td>متدهای سطح کلاینت</td><td>84</td><td><span class="badge info">جزئی</span></td></tr>
<tr><td>متدهای Meet</td><td>30 / 30</td><td><span class="badge ok">کامل</span></td></tr>
<tr><td>پیام‌رسانی</td><td>فقط هسته</td><td><span class="badge info">جزئی</span></td></tr>
<tr><td>گروه‌ها (۵۰ RPC)</td><td>۴ wrapped</td><td><span class="badge info">جزئی</span></td></tr>
<tr><td>استوری، نظرسنجی، کیف پول، بانک، تبلیغات</td><td>۰ wrapped</td><td><span class="badge">فقط RPC خام</span></td></tr>
</tbody>
</table>
</div>

<p>نبود wrapper به معنی نبود قابلیت نیست — <code>client.call(...)</code> به همه ۶۸۳ مورد می‌رسد.</p>

<h2 id="index">انحراف پروتکل</h2>

<p>
  ایندکس به بیلد وب <code>5.5.1</code> پین شده است. وقتی بله یک endpoint را
  تغییر دهد، فراخوانی‌ها با <code>UNIMPLEMENTED</code> یا
  <code>INVALID_ARGUMENT</code> شکست می‌خورند. با
  <code>scripts/build_protocol_index.py</code> بازتولید کنید.
</p>

<h2 id="rtc">رسانه</h2>

<ul>
  <li><strong>ورود به اتاق نیاز به LiveKit دارد.</strong> <code>join_conference</code> بدون <code>connect=True</code> فقط RPCهای فراداده را اجرا می‌کند.</li>
  <li><strong>بدون کمک‌کننده پردازش صدا.</strong> کتابخانه یک آبجکت اتاق به شما می‌دهد؛ ضبط، میکس و کدک‌ها با شماست.</li>
  <li><strong>ویدیو اختیاری است ولی کم تست شده.</strong> پیش‌فرض بودن صدا دلیل دارد.</li>
  <li><strong>ضبط و پخش RPC هستند، نه کپچر محلی.</strong> از زیرساخت بله می‌خواهند کار را انجام دهد.</li>
</ul>

<h2 id="media-uploads">آپلودها</h2>

<ul>
  <li>جریان سه‌مرحله‌ای آشکار است، نه پنهان. در بله RPC واحدی به نام «ارسال فایل» وجود ندارد.</li>
  <li>ابعاد رسانه مسئولیت فراخواننده است؛ کتابخانه <code>1</code> جایگزین می‌کند تا variant از رمزگذاری جان سالم ببرد، که با «درست بودن» یکی نیست.</li>
  <li>گفتگوهای رمزنگاری‌شده (<code>nasimEncryptedMessage</code>) پشتیبانی نمی‌شوند — آن به تبادل کلید سمت کلاینت نیاز دارد.</li>
</ul>

<h2 id="browser-extract">استخراج نشست مرورگر</h2>

<ul>
  <li>Chromium باید بسته باشد، یا پروفایل کپی شود، چون پایگاه داده کوکی قفل است.</li>
  <li>کوکی‌های رمزنگاری‌شده با Keychain در macOS رمزگشایی نمی‌شوند.</li>
  <li>تب‌های کانتینری Firefox به‌عنوان کانتینر پیش‌فرض در نظر گرفته می‌شوند.</li>
</ul>

<h2 id="scale">نکات عملیاتی</h2>

<div class="table-wrap">
<table>
<thead><tr><th>حوزه</th><th>واقعیت</th></tr></thead>
<tbody>
<tr><td>تحویل آپدیت</td><td>صف در حافظه؛ اگر پروسه بمیرد، آپدیت‌های پردازش‌نشده از دست می‌روند</td></tr>
<tr><td>ذخیره‌سازی FSM</td><td>به‌طور پیش‌فرض <code>MemoryStorage</code> — بین workerها مشترک نیست</td></tr>
<tr><td>اتصال مجدد</td><td>حلقه backoff خودکار ندارد؛ <code>TransportError</code> را بگیرید و خودتان دوباره وصل شوید</td></tr>
<tr><td>محدودیت نرخ</td><td>به <code>FloodWait.seconds</code> احترام بگذارید؛ throttle سمت کلاینت وجود ندارد</td></tr>
<tr><td>تردینگ</td><td>فقط ناهمگام. یک کلاینت برای هر حلقه رویداد.</td></tr>
</tbody>
</table>
</div>

<h2 id="legal">حقوقی</h2>

<div class="warn">
  <strong>کلاینت غیررسمی.</strong>
  <p>
    وابسته به بله نیست و تأیید نشده است. استفاده از آن ممکن است با شرایط خدمات
    بله در تضاد باشد، و حساب‌های خودکار می‌توانند محدود شوند. با حسابی تست
    کنید که از دست دادنش برایتان قابل تحمل باشد.
  </p>
</div>
"""


# ----------------------------------------------------------------------
CONTRIBUTING_FA = """
<h1>مشارکت</h1>
<p class="lead">راه‌اندازی، قراردادها، و دو دستوری که باید سبز بمانند.</p>

<h2 id="setup">راه‌اندازی</h2>

<pre><code>git clone https://github.com/iloveforduck/bale-xyz.git
cd bale-xyz
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,voice]"</code></pre>

<h2 id="commands">دو دروازه</h2>

<pre><code>python -m pytest tests/ -q      # 73 تست
bale-xyz info                   # ایندکس پروتکل بارگذاری می‌شود</code></pre>

<h2 id="layout">ساختار</h2>

<pre><code>src/balexyz/
├── dynamic.py          ایندکس پروتکل → کلاس‌های protobuf
├── client.py           سطح ۸۴ متدی
├── rpc.py              call / invoke / پروکسی‌ها
├── botapi.py           tapi.bale.ai
├── session.py          رشته‌های jwt + کوکی‌های مرورگر
├── events.py           رویدادهای تایپ‌دار
├── filters.py          جبر فیلترها
├── fsm.py              ماشین‌های حالت
├── helpers.py          سازنده‌های payload
├── models.py           پوشش‌های message/user/chat
├── types/              مدل‌های dataclass
├── transports/         websocket.py, grpc.py
└── proto/              index.json + *_pb2.py

scripts/
├── build_protocol_index.py   بازتولید از protocol.json
└── build_docs.py             همین سایت مستندات

docs/                   HTML تولیدشده (commit شده)
tests/                  ۷۳ تست
</code></pre>

<h2 id="conventions">قراردادها</h2>

<ul>
  <li><strong>snake_case همه‌جا در پایتون.</strong> dictهای payload با هر دو شکل ساخته می‌شوند، ولی هر چیزی که به فراخواننده برگردد نرمال‌سازی می‌شود.</li>
  <li><strong>شبکه در تست‌ها ممنوع.</strong> ترنسپورت را fake کنید، یا از بایت‌های ثبت‌شده استفاده کنید.</li>
  <li><strong>فرمت‌های سیم را با بایت واقعی پین کنید.</strong> اگر رمزگذاری را دست زدید، یک فیکسچر از کپچر اضافه کنید — نه dict دست‌نویس.</li>
  <li><strong>هر commit یک موضوع.</strong> بازتولید پروتکل در commit جداگانه، تا رگرسیون قابل bisect باشد.</li>
  <li><strong>type hint روی متدهای عمومی؛</strong> طول خط <code>ruff</code> برابر ۱۰۰.</li>
</ul>

<h2 id="adding-method">افزودن wrapper</h2>

<ol class="steps">
<li>RPC را پیدا کنید: <code>bale-xyz search topic</code>.</li>
<li>امضایش را بخوانید: <code>bale-xyz describe SERVICE METHOD</code>.</li>
<li>متد را روی <code>Client</code> بنویسید، که <code>dynamic.to_dict(response)</code> یا خود پاسخ را برگرداند.</li>
<li>با یک <code>client.call</code> استاب‌شده که payload را ثبت می‌کند تست کنید.</li>
</ol>

<pre><code>async def my_new_thing(self, chat_id: str | int | Peer) -> dict[str, Any]:
    \"\"\"خلاصه یک‌خطی از آنچه کاربر می‌گیرد.\"\"\"
    response = await self.call(
        "bale.some.v1.Service",
        "SomeMethod",
        {"peer": Peer.parse(chat_id).to_dict()},
    )
    return dynamic.to_dict(response)</code></pre>

<h2 id="docs">بازسازی این مستندات</h2>

<p>از چسباندن فرمول‌ها خودداری کنید. اجرا کنید:</p>

<pre><code>python scripts/build_docs.py</code></pre>

<p>این اسکریپت همه فایل‌های HTMLی که تولید می‌کند را اسکن می‌کند، پس <code>assets/search-index.json</code> را هم بازتولید می‌کند.</p>

<h2 id="prose">سبک نوشتن</h2>

<ul>
  <li>جملات کوتاه. اعداد مشخص.</li>
  <li>بگویید چه چیزی تأیید شده و چه چیزی نه — <a href="limitations.html">صفحه محدودیت‌ها</a> دقیقاً به همین دلیل وجود دارد.</li>
  <li>هر قطعه کد باید همان‌طور که نوشته شده اجرا شود، یا بگوید چرا نمی‌تواند.</li>
</ul>

<h2 id="license">مجوز</h2>

<p>MIT. با مشارکت می‌پذیرید که کارتان با همین شرایط منتشر شود.</p>
"""


PAGES_C_FA = [
    API_CLIENT_FA,
    API_TYPES_FA,
    API_PROTOCOL_FA,
    ENUMS_FA,
    CLI_FA,
    PROTOCOL_FA,
    HAR_FA,
    LIMITATIONS_FA,
    CONTRIBUTING_FA,
]
