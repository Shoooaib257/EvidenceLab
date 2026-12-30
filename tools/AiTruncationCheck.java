import com.sun.net.httpserver.HttpServer;
import dev.litreview.service.AiProvider;
import java.net.InetSocketAddress;
import java.util.*;

/** A cut-off answer must be retried with more room, never returned as if it were whole. */
public class AiTruncationCheck {
    public static void main(String[] args) throws Exception {
        List<Integer> limits = new ArrayList<>();
        int[] cutFirst = {1};
        var server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        server.createContext("/", x -> {
            var m = java.util.regex.Pattern.compile("\"max_tokens\":(\\d+)").matcher(new String(x.getRequestBody().readAllBytes()));
            m.find();
            limits.add(Integer.parseInt(m.group(1)));
            boolean cut = limits.size() <= cutFirst[0];
            byte[] body = ("{\"choices\":[{\"finish_reason\":\"" + (cut ? "length" : "stop") + "\",\"message\":{\"content\":\"" + (cut ? "{\\\"a\\\":" : "whole") + "\"}}]}").getBytes();
            x.sendResponseHeaders(200, body.length);
            x.getResponseBody().write(body);
            x.close();
        });
        server.start();
        try {
            var config = new AiProvider.Config("Local model", "http://127.0.0.1:" + server.getAddress().getPort(), "", "m", List.of(), "");
            String text = AiProvider.chat(config, "s", "u", null, null, 100);
            if (!text.equals("whole") || !limits.equals(List.of(100, 200))) throw new AssertionError("Got " + text + " with limits " + limits);
            limits.clear();
            cutFirst[0] = 99;
            try { AiProvider.chat(config, "s", "u", null, null, 100); throw new AssertionError("Cut-off answer was returned"); }
            catch (AiProvider.AiException e) { if (!e.getMessage().contains("cut off")) throw new AssertionError(e.getMessage()); }
            System.out.println("PASS: cut-off answers are retried with a higher limit, then reported");
        } finally { server.stop(0); }
    }
}
