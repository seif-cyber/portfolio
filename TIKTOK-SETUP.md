# إعداد عدد فولورز التيك توك على الكارت

بعد الإعداد ده (مرة واحدة بس)، عدد فولورز التيك توك على `seifhossam.com/card` هيتحدّث لوحده كل 6 ساعات.

**مهم:** الـ Client secret والأكواد السرية **ماتتبعتش في أي شات** ولا تتكتب في أي ملف. مكانها الوحيد هو GitHub Secrets.

---

## 1) الـ App على TikTok for Developers

على [developers.tiktok.com](https://developers.tiktok.com):

1. **Manage apps** ← **Connect an app** ← اختار حسابك الشخصي.
2. **App details**:
   - App name: `Seif Card`
   - App icon: أي صورة مربعة (مثلاً لوجو VOLT FIT)
   - Category: أي حاجة مناسبة (مثلاً Lifestyle)
   - Description: `Shows my TikTok follower count on my personal digital card.`
   - Terms of Service URL: `https://seifhossam.com/card/terms/`
   - Privacy Policy URL: `https://seifhossam.com/card/privacy/`
   - Platforms: **Web** ← Website URL: `https://seifhossam.com`
3. **Products** ← **Add products** ← **Login Kit**:
   - Redirect URI (Web): `https://seifhossam.com/card/tiktok-callback/`
4. **Scopes**: فعّل `user.info.basic` و `user.info.stats`.
5. **Sandbox** (فوق في الصفحة): اعمل Sandbox جديد ← **Target users** ← ضيف حسابك `@khoz3a`.
   كده الـ App يشتغل على حسابك من غير ما التيك توك يراجعه.
6. من الـ Sandbox خد **Client key** و **Client secret**.

## 2) الأسرار على GitHub

في الريبو `seif-cyber/portfolio` ← **Settings** ← **Secrets and variables** ← **Actions** ← **New repository secret**، ضيف:

| الاسم | القيمة |
|---|---|
| `TIKTOK_CLIENT_KEY` | الـ Client key |
| `TIKTOK_CLIENT_SECRET` | الـ Client secret |
| `GH_SECRETS_TOKEN` | توكن GitHub (الخطوة اللي تحت) |

**إزاي تعمل `GH_SECRETS_TOKEN`:** التوكن ده بيسمح للمهمة إنها تحفظ تسجيل الدخول بتاع التيك توك وتجدده لوحدها.

1. GitHub ← صورتك فوق ← **Settings** ← **Developer settings** ← **Personal access tokens** ← **Fine-grained tokens** ← **Generate new token**.
2. Expiration: سنة (أو أطول حاجة متاحة). ابقى جدده لما يخلص.
3. Repository access: **Only select repositories** ← `seif-cyber/portfolio`.
4. Permissions ← Repository permissions ← **Secrets: Read and write**.
5. Generate، وانسخه وحطه في Secret اسمه `GH_SECRETS_TOKEN`.

## 3) الربط (مرة واحدة)

1. افتح `https://seifhossam.com/card/tiktok-callback/`
2. الصق الـ **Client key** (مش الـ secret) واضغط **افتح TikTok واسمح**، وبعدين اضغط **Allow**.
3. هترجع على نفس الصفحة وفيها كود. اضغط **انسخ الكود**.
4. **بسرعة** (الكود بيخلص بعد دقايق): الريبو ← **Actions** ← **TikTok followers** ← **Run workflow** ← الصق الكود في `auth_code` ← **Run workflow**.
5. لما تخلص بعلامة صح خضرا، الرقم هيظهر على الكارت خلال دقيقتين.

بعد كده كل حاجة أوتوماتيك كل 6 ساعات. وتقدر تشغّل المهمة في أي وقت من **Run workflow** وانت سايب `auth_code` فاضي.

## لو حصلت مشكلة

- **المهمة فشلت بعلامة X حمرا:** افتحها واقرا رسالة الخطأ.
  - `Missing ... secrets`: فيه Secret ناقص أو اسمه غلط.
  - `invalid_grant`: الكود خلص أو الربط وقف. اعمل خطوة 3 تاني.
  - `user.info.stats was not granted`: الصلاحية مش متفعلة في الـ App. فعّلها واعمل خطوة 3 تاني.
- **الرقم مش ظاهر على الكارت:** الكارت بيعرض `@khoz3a` بس لحد ما أول رقم يتحفظ، فالصفحة مش بتبوظ.
- **GitHub بيوقف المهام المجدولة** لو الريبو فضل 60 يوم من غير أي تغيير. لو حصل، هتلاقي زرار **Enable workflow** في Actions.
