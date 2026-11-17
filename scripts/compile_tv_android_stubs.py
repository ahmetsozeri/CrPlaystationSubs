"""Host JVM syntax/type smoke for Android TV source using minimal API *test stubs*.

THIS IS NOT Android SDK, Gradle, an APK, a device test, or HDMI acceptance.
Real Android API compatibility must be confirmed on Android SDK and ONVO TV.
"""
from __future__ import annotations
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'android-tv/app/src/main/java/com/crplaystationsubs/tv'
STUBS = {
 'android/R.java': 'package android; public final class R {public static final class drawable {public static final int ic_media_play=1;}}',
 'android/content/Context.java': '''package android.content;
   public class Context {
      public static final String WINDOW_SERVICE="window", NOTIFICATION_SERVICE="notification";
      public static final int MODE_PRIVATE=0;
      public Object getSystemService(String name){return null;}
      public SharedPreferences getSharedPreferences(String name,int mode){return null;}
      public android.content.res.Resources getResources(){return null;}
      public String getPackageName(){return "";}
      public void startActivity(Intent i){}
      public void startForegroundService(Intent i){}
      public void startService(Intent i){}
      public boolean stopService(Intent i){return false;}
   }''',
 'android/content/SharedPreferences.java': '''package android.content;
   public interface SharedPreferences {String getString(String key,String def);int getInt(String key,int def);
       boolean getBoolean(String key,boolean def);long getLong(String key,long def);Editor edit();
       interface Editor {Editor putString(String k,String v);Editor putInt(String k,int v);
           Editor putBoolean(String k,boolean v);Editor putLong(String k,long v);Editor remove(String k);void apply();}}
   ''',
 'android/content/Intent.java': '''package android.content;
   public class Intent {public Intent(Context c,Class<?> cl){}public Intent(String s,android.net.Uri uri){}
       public Intent setAction(String action){return this;}public String getAction(){return "";}}
   ''',
 'android/content/res/Resources.java': '''package android.content.res;
   public class Resources {public android.util.DisplayMetrics getDisplayMetrics(){return null;}}''',
 'android/util/DisplayMetrics.java':'package android.util; public class DisplayMetrics {public float density=1f;}',
 'android/app/Activity.java':'''package android.app;
   public class Activity extends android.content.Context {
       protected void onCreate(android.os.Bundle state){}
       protected void onResume(){}
       public void onWindowFocusChanged(boolean focused){}
       public boolean hasWindowFocus(){return true;}
       public android.view.View getCurrentFocus(){return null;}
       public boolean dispatchKeyEvent(android.view.KeyEvent event){return false;}
       public void setContentView(android.view.View v){}
       public void runOnUiThread(Runnable run){}
       protected void onDestroy(){}
   }''',
 'android/app/Service.java':'''package android.app;
   public class Service extends android.content.Context {
       public static final int START_STICKY=1,START_NOT_STICKY=2;
       public void onCreate(){}public int onStartCommand(android.content.Intent intent,int flags,int id){return 0;}
       public void onDestroy(){}public android.os.IBinder onBind(android.content.Intent i){return null;}
       public void stopSelf(){}public void startForeground(int id,Notification notice){}
   }''',
 'android/app/Notification.java':'''package android.app;
   public class Notification {public static class Builder {
       public Builder(android.content.Context context,String channel){}
       public Builder setContentTitle(String text){return this;}
       public Builder setContentText(String text){return this;}
       public Builder setSmallIcon(int icon){return this;}
       public Builder setContentIntent(PendingIntent p){return this;}
       public Notification build(){return null;}
   }}''',
 'android/app/NotificationChannel.java':'''package android.app;
   public class NotificationChannel {public NotificationChannel(String id,String name,int importance){}}''',
 'android/app/NotificationManager.java':'''package android.app;
   public class NotificationManager {public static final int IMPORTANCE_LOW=1;
       public void createNotificationChannel(NotificationChannel channel){} }''',
 'android/app/PendingIntent.java':'''package android.app;
   public class PendingIntent {public static final int FLAG_UPDATE_CURRENT=1,FLAG_IMMUTABLE=2;
       public static PendingIntent getActivity(android.content.Context c,int id,android.content.Intent i,int flags){return null;}}
   ''',
 'android/app/AlertDialog.java':'''package android.app;
   public class AlertDialog {public static class Builder {
       public Builder(android.content.Context c){}
       public Builder setTitle(String value){return this;}
       public Builder setMessage(String value){return this;}
       public Builder setPositiveButton(String text,Object callback){return this;}
       public AlertDialog show(){return null;}
   }}''',
 'android/net/Uri.java':'package android.net; public class Uri {public static Uri parse(String s){return null;}}',
 'android/os/Build.java':'package android.os; public class Build {public static final String MODEL="Host API Stub";public static class VERSION {public static int SDK_INT=28;}}',
 'android/os/Bundle.java':'package android.os; public class Bundle {}',
 'android/os/IBinder.java':'package android.os; public interface IBinder {}',
 'android/os/Looper.java':'package android.os; public class Looper {public static Looper getMainLooper(){return null;}}',
 'android/os/Handler.java':'''package android.os; public class Handler {
       public Handler(Looper loop){}public boolean post(Runnable r){return true;}
       public boolean postDelayed(Runnable r,long ms){return true;}
       public void removeCallbacks(Runnable r){}
   }''',
 'android/os/SystemClock.java':'package android.os; public final class SystemClock {public static long elapsedRealtime(){return 0;}}',
 'android/provider/Settings.java':'''package android.provider;
   public class Settings {public static final String ACTION_MANAGE_OVERLAY_PERMISSION="", ACTION_APPLICATION_DETAILS_SETTINGS="";
       public static boolean canDrawOverlays(android.content.Context c){return false;}}''',
 'android/text/Editable.java':'''package android.text; public interface Editable extends CharSequence {}''',
 'android/text/TextWatcher.java':'''package android.text; public interface TextWatcher {
     void beforeTextChanged(CharSequence s,int start,int count,int after);
     void onTextChanged(CharSequence s,int start,int before,int count);
     void afterTextChanged(Editable s);}
     ''',
 'android/text/InputType.java':'package android.text; public class InputType {public static final int TYPE_CLASS_NUMBER=2;}',
 'android/graphics/Color.java':'''package android.graphics;
   public class Color {public static final int WHITE=0xffffffff,BLACK=0xff000000,TRANSPARENT=0;public static int rgb(int r,int g,int b){return 0;}}
   ''',
 'android/graphics/Typeface.java':'''package android.graphics;
   public class Typeface {public static final Typeface DEFAULT=new Typeface();public static final int BOLD=1;}
   ''',
 'android/graphics/PixelFormat.java':'package android.graphics; public class PixelFormat {public static final int TRANSLUCENT=1;}',
 'android/view/KeyEvent.java':'''package android.view; public class KeyEvent {
       public static final int KEYCODE_DPAD_CENTER=23,KEYCODE_ENTER=66,ACTION_UP=1;
       public int getKeyCode(){return 0;}public int getAction(){return 0;}
   }''',
 'android/view/Gravity.java':'package android.view; public class Gravity {public static final int CENTER=1,BOTTOM=2,CENTER_HORIZONTAL=4;}',
 'android/view/View.java':'''package android.view;
   public class View {public View(android.content.Context c){}
       public static final int INVISIBLE=4,VISIBLE=0;
       public interface OnClickListener {void onClick(View v);}
       public interface OnFocusChangeListener {void onFocusChange(View v, boolean focused);}
       public void setOnClickListener(OnClickListener listener){}
       public void setOnFocusChangeListener(OnFocusChangeListener listener){}
       public void setMinHeight(int height){} public void post(Runnable runnable){}
       public boolean requestFocus(){return true;}
       public boolean hasWindowFocus(){return true;}
       public boolean performClick(){return true;}
       public void setFocusableInTouchMode(boolean value){}
       public void setContentDescription(CharSequence label){}
       public static int generateViewId(){return 123;}
       public void setId(int id){}public int getId(){return 123;}
       public void setNextFocusDownId(int id){}public void setNextFocusUpId(int id){}
       public void setVisibility(int state){}public void setBackgroundColor(int color){}
       public void setPadding(int l,int t,int r,int b){} }
   ''',
 'android/view/ViewGroup.java':'''package android.view;
   public class ViewGroup extends View {public ViewGroup(android.content.Context c){super(c);}
       public void addView(View v){}public void addView(View v,LayoutParams p){}
       public static class LayoutParams {public static final int MATCH_PARENT=-1,WRAP_CONTENT=-2;
           public LayoutParams(int width,int height){}} }''',
 'android/view/WindowManager.java':'''package android.view;
   public interface WindowManager {void addView(View v,LayoutParams l);void removeView(View v);
       class LayoutParams {public static final int MATCH_PARENT=-1,WRAP_CONTENT=-2;
           public static final int TYPE_APPLICATION_OVERLAY=2038, TYPE_PHONE=2002;
           public static final int FLAG_NOT_FOCUSABLE=8, FLAG_NOT_TOUCHABLE=16, FLAG_LAYOUT_IN_SCREEN=256;
           public int gravity,y; public LayoutParams(int w,int h,int type,int flags,int format){} }
   }''',
 'android/widget/TextView.java':'''package android.widget;
   public class TextView extends android.view.View {
       public TextView(android.content.Context c){super(c);}
       public void setText(String value){}public void setTextColor(int color){}
       public void setTextSize(float size){}public void setTypeface(android.graphics.Typeface typeface,int style){}
       public void setGravity(int gravity){}public void setShadowLayer(float r,float x,float y,int color){}
   }''',
 'android/widget/EditText.java':'''package android.widget;
   public class EditText extends TextView {public EditText(android.content.Context c){super(c);}
       public void setSingleLine(boolean x){}public void setHintTextColor(int c){}public void setHint(String h){}
       public void setInputType(int input){}public CharSequence getText(){return "";}
       public void addTextChangedListener(android.text.TextWatcher listener){}
       public void setText(String text){}
       }
   ''',
 'android/widget/Button.java':'''package android.widget;
   public class Button extends TextView {public Button(android.content.Context c){super(c);}
       public void setAllCaps(boolean b){}public void setFocusable(boolean b){}
   }''',
 'android/widget/LinearLayout.java':'''package android.widget;
   public class LinearLayout extends android.view.ViewGroup {
       public static final int VERTICAL=1,HORIZONTAL=0;
       public LinearLayout(android.content.Context c){super(c);}
       public void setOrientation(int direction){}
       public static class LayoutParams extends android.view.ViewGroup.LayoutParams {
           public LayoutParams(int w,int h,float weight){super(w,h);}}
   }''',
 'android/widget/ScrollView.java':'''package android.widget;
   public class ScrollView extends android.view.ViewGroup {public ScrollView(android.content.Context c){super(c);}
       public void setFillViewport(boolean b){}
   }''',
 'android/widget/Toast.java':'''package android.widget;
   public class Toast {public static final int LENGTH_SHORT=0,LENGTH_LONG=1;
       public static Toast makeText(android.content.Context c,String msg,int howlong){return null;}
       public void show(){}
   }''',
 'org/json/JSONArray.java':'''package org.json;
   public class JSONArray {public int length(){return 0;}
       public JSONObject getJSONObject(int index){return null;}}
   ''',
 'org/json/JSONObject.java':'''package org.json;
   public class JSONObject {public JSONObject(){}public JSONObject(String text){}
       public JSONObject put(String k,String v){return this;}public JSONObject put(String k,long v){return this;}
       public String getString(String k){return "";}public JSONArray getJSONArray(String k){return null;}
       public JSONObject getJSONObject(String k){return null;}
       public String optString(String k,String d){return d;}public long optLong(String k,long d){return d;}
       public boolean optBoolean(String k,boolean d){return d;}
   }''',
}

def main() -> int:
    if not (SRC / 'OverlayService.java').is_file():
        print('Android sources missing')
        return 2
    with tempfile.TemporaryDirectory(prefix='crps-tv-android-stub-compile-') as temp:
        root = Path(temp)
        for relative, code in STUBS.items():
            file = root / relative
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text(code, encoding='utf-8')
        java_files = sorted(str(x) for x in root.rglob('*.java')) + sorted(str(x) for x in SRC.glob('*.java'))
        output = root / 'classes'
        proc = subprocess.run(['javac','-encoding','UTF-8','-d',str(output),*java_files],
                              text=True,capture_output=True,timeout=25)
        if proc.returncode:
            print(proc.stderr)
            return proc.returncode
        print(f'HOST ANDROID API STUB COMPILE PASS: {len(java_files)} Java files')
        print('WARNING: Not Android SDK, Gradle, APK or ONVO hardware acceptance')
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
