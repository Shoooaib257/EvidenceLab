package dev.litreview.research;

import com.fasterxml.jackson.databind.*;
import dev.litreview.model.*;
import java.nio.file.*;
import java.util.*;

/** Feeds altered copies of accepted quotes and chart numbers to the app's own checks. args: raw session dir. */
public class GuardStress {
    static final Map<String, int[]> OUT = new LinkedHashMap<>();
    static void tally(String name, boolean accepted) { int[] c = OUT.computeIfAbsent(name, k -> new int[2]); c[0]++; if (accepted) c[1]++; }

    public static void main(String[] args) throws Exception {
        ObjectMapper m = new ObjectMapper().configure(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES, false);
        Random rnd = new Random(42);
        List<Path> files;
        try (var s = Files.list(Path.of(args[0]))) { files = s.filter(p -> p.toString().endsWith("-balanced.json")).sorted().toList(); }
        for (Path f : files) {
            JsonNode session = m.readTree(f.toFile()).path("session");
            List<Paper> sources = new ArrayList<>();
            List<List<String>> quotes = new ArrayList<>();
            for (JsonNode n : session.path("sources")) {
                Paper p = m.convertValue(n, Paper.class);
                quotes.add(new ArrayList<>(new LinkedHashSet<>(p.getInsights().stream().map(i -> Citations.safe(i.getEvidence())).filter(q -> !q.isBlank()).toList())));
                p.setInsights(new ArrayList<>()); // sourceText also reads stored evidence, which would make the test circular
                sources.add(p);
            }
            List<String> vocabulary = new ArrayList<>();
            sources.forEach(p -> { for (String w : Citations.safe(p.getAbstractText()).split("\\s+")) if (w.matches("[a-z]{5,}")) vocabulary.add(w); });
            for (int i = 0; i < sources.size(); i++) {
                Paper p = sources.get(i);
                for (String q : quotes.get(i)) {
                    String[] w = q.trim().split("\\s+");
                    tally("Q|harmless|Original quote", Citations.quoteFound(q, p));
                    tally("Q|harmless|Upper case, doubled spaces", Citations.quoteFound(String.join("  ", w).toUpperCase(Locale.ROOT), p));
                    if (q.matches(".*[-\u2010-\u2014].*")) tally("Q|harmless|Hyphen or dash glyph changed", Citations.quoteFound(swapDash(q), p));
                    if (w.length < 5) continue;
                    int at = 1 + rnd.nextInt(w.length - 2);
                    String[] sub = w.clone();
                    do sub[at] = vocabulary.get(rnd.nextInt(vocabulary.size())); while (sub[at].equalsIgnoreCase(w[at]));
                    tally("Q|harmful|One word replaced", Citations.quoteFound(String.join(" ", sub), p));
                    List<String> del = new ArrayList<>(List.of(w)); del.remove(at);
                    tally("Q|harmful|One word deleted", Citations.quoteFound(String.join(" ", del), p));
                    List<String> neg = new ArrayList<>(List.of(w)); neg.add(at, "not");
                    tally("Q|harmful|\u201cnot\u201d inserted", Citations.quoteFound(String.join(" ", neg), p));
                    if (q.matches(".*\\d.*")) tally("Q|harmful|One digit changed", Citations.quoteFound(digit(q, rnd), p));
                    if (sources.size() > 1) {
                        int other; do other = rnd.nextInt(sources.size()); while (other == i);
                        tally("Q|harmful|Quote credited to another paper", Citations.quoteFound(q, sources.get(other)));
                    }
                }
            }
            for (JsonNode n : session.path("chart")) {
                String q = n.path("quote").asText(), v = written(n.path("value").asDouble(), q), doi = n.path("doi").asText(), measure = n.path("measure").asText();
                boolean ci = !n.path("ciLow").isNull() && !n.path("ciLow").isMissingNode();
                String lo = ci ? written(n.path("ciLow").asDouble(), q) : "", hi = ci ? written(n.path("ciHigh").asDouble(), q) : "";
                tally("C|harmless|Original point", ok(measure, v, lo, hi, doi, q, sources));
                tally("C|harmful|Value digit changed", ok(measure, digit(v, rnd), lo, hi, doi, q, sources));
                tally("C|harmful|Value multiplied by ten", ok(measure, plain(n.path("value").asDouble() * 10), lo, hi, doi, q, sources));
                if (ci) tally("C|harmful|Interval bounds swapped", ok(measure, v, hi, lo, doi, q, sources));
                for (Paper p : sources) if (!p.getCiteKey().equals(doi)) { tally("C|harmful|Credited to another paper", ok(measure, v, lo, hi, p.getCiteKey(), q, sources)); break; }
            }
        }
        Map<String, Object> json = new LinkedHashMap<>();
        OUT.forEach((k, c) -> json.put(k, Map.of("tested", c[0], "accepted", c[1])));
        System.out.println(m.writerWithDefaultPrettyPrinter().writeValueAsString(json));
    }
    static boolean ok(String measure, String v, String lo, String hi, String doi, String q, List<Paper> s) { return ChartData.verify("Outcome", measure, v, lo, hi, "", doi, q, s) != null; }
    /** Storage drops trailing zeros (2.10 becomes 2.1), so restore the spelling the quote uses. */
    static String written(double d, String q) {
        String p = plain(d);
        for (String z : new String[] {p, p + "0", p + ".0", p + ".00", p + "00"})
            if (java.util.regex.Pattern.compile("(?<![\\d.])" + java.util.regex.Pattern.quote(z) + "(?!\\d|\\.\\d)").matcher(q).find()) return z;
        return p;
    }
    static String plain(double d) { return java.math.BigDecimal.valueOf(d).setScale(6, java.math.RoundingMode.HALF_UP).stripTrailingZeros().toPlainString(); }
    static String swapDash(String q) { StringBuilder b = new StringBuilder(); for (char c : q.toCharArray()) b.append(c == '-' ? '\u2013' : c >= '\u2010' && c <= '\u2014' ? '-' : c); return b.toString(); }
    static String digit(String q, Random rnd) {
        List<Integer> at = new ArrayList<>();
        for (int i = 0; i < q.length(); i++) if (q.charAt(i) >= '0' && q.charAt(i) <= '9') at.add(i);
        int i = at.get(rnd.nextInt(at.size()));
        char c = (char) ('0' + (q.charAt(i) - '0' + 1 + rnd.nextInt(9)) % 10);
        return q.substring(0, i) + c + q.substring(i + 1);
    }
}
