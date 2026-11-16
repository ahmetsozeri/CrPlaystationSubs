package org.json;

import java.util.LinkedHashMap;
import java.util.Map;

/**
 * Small JSON object parser ONLY for plain-JVM integration tests. Android's
 * platform org.json implementation is used in the actual APK. This test
 * substitute deliberately rejects invalid JSON, rather than silently passing
 * raw strings through and producing a false-positive networking test.
 */
public final class JSONObject {
    private final Map<String, Object> fields;

    public JSONObject() { fields = new LinkedHashMap<>(); }
    public JSONObject(String json) {
        Parser parser = new Parser(json);
        fields = parser.object();
        parser.space();
        if (!parser.end()) throw new IllegalArgumentException("Unexpected JSON suffix");
    }
    private JSONObject(Map<String, Object> properties) { fields = properties; }
    public JSONObject put(String key, String value) { fields.put(key, value); return this; }
    public JSONObject put(String key, long value) { fields.put(key, value); return this; }
    public String getString(String key) {
        Object value = fields.get(key);
        if (!(value instanceof String)) throw new IllegalArgumentException("Missing string: " + key);
        return (String) value;
    }
    public JSONObject getJSONObject(String key) {
        Object value = fields.get(key);
        if (!(value instanceof Map)) throw new IllegalArgumentException("Missing object: " + key);
        @SuppressWarnings("unchecked") Map<String, Object> properties = (Map<String, Object>) value;
        return new JSONObject(properties);
    }
    public String optString(String key, String fallback) {
        Object value = fields.get(key);
        return value instanceof String ? (String) value : fallback;
    }
    public long optLong(String key, long fallback) {
        Object value = fields.get(key);
        return value instanceof Number ? ((Number) value).longValue() : fallback;
    }
    public boolean optBoolean(String key, boolean fallback) {
        Object value = fields.get(key);
        return value instanceof Boolean ? (Boolean) value : fallback;
    }
    @Override public String toString() {
        StringBuilder out = new StringBuilder("{");
        for (Map.Entry<String, Object> entry : fields.entrySet()) {
            if (out.length() > 1) out.append(',');
            out.append(quote(entry.getKey())).append(':');
            Object value = entry.getValue();
            out.append(value instanceof String ? quote((String) value) : String.valueOf(value));
        }
        return out.append('}').toString();
    }
    private static String quote(String text) {
        StringBuilder out = new StringBuilder("\"");
        for (int index=0; index<text.length(); index++) {
            char c=text.charAt(index);
            if (c=='\\' || c=='\"') out.append('\\').append(c);
            else if (c=='\n') out.append("\\n");
            else if (c=='\r') out.append("\\r");
            else if (c=='\t') out.append("\\t");
            else if (c<0x20) out.append(String.format("\\u%04x", (int)c));
            else out.append(c);
        }
        return out.append('"').toString();
    }
    private static final class Parser {
        final String data;
        int position;
        Parser(String data) { this.data=data; }
        boolean end() { return position==data.length(); }
        void space() {
            while(position<data.length() && Character.isWhitespace(data.charAt(position))) position++;
        }
        char peek() {
            space();
            if (end()) throw new IllegalArgumentException("Incomplete JSON");
            return data.charAt(position);
        }
        void expect(char target) {
            if (peek()!=target) throw new IllegalArgumentException("JSON expected " + target);
            position++;
        }
        Map<String, Object> object() {
            expect('{');
            Map<String,Object> properties=new LinkedHashMap<>();
            if (peek()=='}') { position++; return properties; }
            while (true) {
                if (peek()!='"') throw new IllegalArgumentException("JSON key is not a string");
                String key=string();
                expect(':');
                properties.put(key, value());
                char next=peek();
                if(next=='}') { position++; return properties; }
                expect(',');
            }
        }
        String string() {
            expect('"');
            StringBuilder out=new StringBuilder();
            while (!end()) {
                char c=data.charAt(position++);
                if(c=='"') return out.toString();
                if(c!='\\') { out.append(c); continue; }
                if (end()) throw new IllegalArgumentException("Incomplete JSON escape");
                char escape=data.charAt(position++);
                switch(escape) {
                    case '"': out.append('"'); break;
                    case '\\': out.append('\\'); break;
                    case '/': out.append('/'); break;
                    case 'b': out.append('\b'); break;
                    case 'f': out.append('\f'); break;
                    case 'n': out.append('\n'); break;
                    case 'r': out.append('\r'); break;
                    case 't': out.append('\t'); break;
                    case 'u':
                        if (position+4>data.length()) throw new IllegalArgumentException("Bad Unicode escape");
                        out.append((char) Integer.parseInt(data.substring(position,position+4),16));
                        position+=4;
                        break;
                    default: throw new IllegalArgumentException("Bad JSON escape");
                }
            }
            throw new IllegalArgumentException("Unterminated JSON string");
        }
        Object value() {
            char c=peek();
            if (c=='"') return string();
            if (c=='{') return object();
            if (c=='[') {
                // Arrays are not used by the integration probe, but responses
                // may contain them. Validate boundaries and values properly.
                position++;
                java.util.List<Object> items = new java.util.ArrayList<>();
                if(peek()==']') { position++; return items; }
                while(true) {
                    items.add(value());
                    if(peek()==']') { position++; return items; }
                    expect(',');
                }
            }
            for(String word : new String[]{"true", "false", "null"}) {
                if(data.startsWith(word,position)) {
                    position+=word.length();
                    return word.equals("null") ? null : Boolean.valueOf(word);
                }
            }
            int first=position;
            while(position<data.length() && "-0123456789.eE+".indexOf(data.charAt(position))>=0) position++;
            if(first==position) throw new IllegalArgumentException("Bad JSON value");
            String token=data.substring(first,position);
            try { return token.contains(".") || token.contains("e") || token.contains("E")
                    ? Double.valueOf(token) : Long.valueOf(token); }
            catch(NumberFormatException error) { throw new IllegalArgumentException("Bad JSON number",error); }
        }
    }
}
