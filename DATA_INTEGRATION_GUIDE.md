# دليل تكامل البيانات - نظام فحص المباني السعودي

## نظرة عامة
تم تطوير نظام متكامل لفحص المباني وفقاً لكودة البناء السعودي يتكون من لوحتين منفصلتين مع تكامل كامل للبيانات:

### 1. لوحة الفحص الهندسي (Engineer Dashboard)
**الملف**: `engineer-dashboard.html`
**الغرض**: واجهة الفحص الميداني للمهندسين

**الميزات الرئيسية**:
- 27 فئة فحص كاملة حسب الكودة السعودية
- 4 حالات تقييم: مجتاز، شبه مجتاز، غير مجتاز، غير قابل للقياس
- رفع الصور والملاحظات لكل عنصر
- حفظ تلقائي كل 60 ثانية
- تتبع التقدم في الوقت الفعلي

**تخزين البيانات**:
```javascript
localStorage.setItem('engineerInspectionData', JSON.stringify({
  categories: {}, // بيانات الفئات مع حالات التقييم
  photos: {},     // الصور المرفوعة
  notes: {},      // الملاحظات
  lastSaved: timestamp,
  metadata: {
    inspectorName: '',
    projectName: '',
    location: '',
    inspectionDate: ''
  }
}));
```

### 2. لوحة العميل (Client Dashboard)
**الملف**: `client-dashboard.html`
**الغرض**: عرض إحصائيات المشروع للعملاء

**الميزات الرئيسية**:
- إحصائيات مباشرة من بيانات المهندس
- رسوم بيانية تفاعلية
- قائمة المشاكل والتحذيرات
- معرض الصور من الفحص
- تحديث آلي كل 30 ثانية

## تدفق البيانات (Data Flow)

### 1. من المهندس إلى العميل
```
Engineer Dashboard → localStorage → Client Dashboard
```

### 2. معالجة البيانات في لوحة العميل

#### أ. تحميل البيانات
```javascript
function loadEngineerData() {
    const savedData = localStorage.getItem('engineerInspectionData');
    if (savedData) {
        engineerData = JSON.parse(savedData);
        return true;
    }
    return false;
}
```

#### ب. معالجة البيانات
```javascript
function processEngineerData() {
    // تحويل بيانات المهندس إلى تقرير عميل
    const stats = calculateStatistics();
    const categories = processCategories();
    const issues = generateIssues();
    
    reportData = {
        overallScore: stats.score,
        statistics: stats,
        categories: categories,
        constructionIssues: issues.construction,
        generalLocation: issues.general,
        // ... المزيد
    };
}
```

#### ج. حساب الإحصائيات
```javascript
function calculateStatistics() {
    let passed = 0, warning = 0, failed = 0, notApplicable = 0;
    
    Object.values(engineerData.categories).forEach(category => {
        Object.values(category.items).forEach(item => {
            switch(item.status) {
                case 'passed': passed++; break;
                case 'warning': warning++; break;
                case 'failed': failed++; break;
                case 'not_applicable': notApplicable++; break;
            }
        });
    });
    
    const total = passed + warning + failed + notApplicable;
    const score = total > 0 ? Math.round(((passed + warning * 0.5) / total) * 100) : 0;
    
    return { passed, warning, failed, notApplicable, total, score };
}
```

## الحالات المختلفة

### 1. لا توجد بيانات (No Data State)
عندما لا توجد بيانات من المهندس:
- عرض شاشة "لا توجد بيانات متاحة"
- أزرار للانتقال للفحص الهندسي
- خيار لعرض بيانات تجريبية

### 2. بيانات حية (Live Data)
عندما توجد بيانات من المهندس:
- عرض الإحصائيات الفعلية
- تحديث في الوقت الفعلي
- عرض تاريخ آخر تحديث

### 3. التحديث التلقائي
```javascript
// تحديث تلقائي كل 30 ثانية
setInterval(() => {
    const newData = loadEngineerData();
    if (hasDataChanged(newData)) {
        processEngineerData();
        updateDisplay();
    }
}, 30000);
```

## كيفية الاستخدام

### للمهندسين:
1. افتح `engineer-dashboard.html`
2. أدخل معلومات المشروع والمفتش
3. ابدأ الفحص من خلال الفئات المختلفة
4. حدد حالة كل عنصر (مجتاز، شبه مجتاز، غير مجتاز، غير قابل للقياس)
5. أضف الصور والملاحظات حسب الحاجة
6. البيانات تُحفظ تلقائياً

### للعملاء:
1. افتح `client-dashboard.html`
2. عرض الإحصائيات المباشرة من الفحص
3. استخدم زر "تحديث" للحصول على أحدث البيانات
4. عرض التفاصيل والصور من الفحص

## الأمان والموثوقية

### 1. حفظ البيانات
- استخدام localStorage للحفظ المحلي
- حفظ تلقائي كل دقيقة في لوحة المهندس
- نسخ احتياطية من البيانات

### 2. التحقق من البيانات
- التحقق من صحة البيانات قبل المعالجة
- معالجة الأخطاء في حالة فقدان البيانات
- عرض رسائل خطأ واضحة

### 3. الأداء
- تحديث انتقائي للواجهة
- تحميل البيانات عند الحاجة فقط
- تحسين استخدام الذاكرة

## التطوير المستقبلي

### 1. ميزات مخطط لها
- تصدير التقارير بصيغة PDF
- تصدير البيانات بصيغة Excel
- مزامنة مع خادم مركزي
- إشعارات الوقت الفعلي

### 2. تحسينات تقنية
- ضغط البيانات للحفظ
- تشفير البيانات الحساسة
- API للتكامل مع أنظمة خارجية

## استكشاف الأخطاء

### مشاكل شائعة:
1. **لا تظهر البيانات في لوحة العميل**
   - تأكد من إكمال الفحص في لوحة المهندس
   - استخدم زر "تحديث" في لوحة العميل
   - تحقق من وجود بيانات في localStorage

2. **البيانات لا تُحفظ**
   - تأكد من عمل localStorage في المتصفح
   - تحقق من عدم تعطيل JavaScript
   - امسح cache المتصفح إذا لزم الأمر

3. **الصور لا تظهر**
   - تأكد من صيغة الصورة المدعومة
   - تحقق من حجم الصورة (أقل من 5MB)
   - تأكد من رفع الصورة بنجاح

---

**تم تطوير هذا النظام وفقاً لمعايير كودة البناء السعودي ومتطلبات الفحص الهندسي الميداني.**
