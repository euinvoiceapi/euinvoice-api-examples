import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;

public class GeneratePeppolBis {
    public static void main(String[] args) throws IOException, InterruptedException {
        String type = args.length == 0 ? "380" : args[0];
        if (args.length > 1 || !(type.equals("380") || type.equals("381"))) {
            throw new IllegalArgumentException("Usage: java java/GeneratePeppolBis.java [380|381]");
        }
        String apiKey = System.getenv("EUINVOICE_API_KEY");
        if (apiKey == null || apiKey.isBlank()) {
            throw new IllegalStateException("Set EUINVOICE_API_KEY before running this example.");
        }
        String baseUrl = System.getenv().getOrDefault("EUINVOICE_API_BASE_URL", "https://euinvoiceapi.com")
            .replaceFirst("/+$", "");
        HttpRequest request = HttpRequest.newBuilder()
            .uri(URI.create(baseUrl + "/v1/markets/be/invoices/generate/peppol-bis/xml"))
            .timeout(Duration.ofSeconds(30))
            .header("X-API-Key", apiKey)
            .header("Content-Type", "application/json")
            .POST(HttpRequest.BodyPublishers.ofFile(Path.of("invoice-peppol-" + type + ".json")))
            .build();
        HttpResponse<byte[]> response = HttpClient.newHttpClient().send(
            request, HttpResponse.BodyHandlers.ofByteArray()
        );
        if (response.statusCode() != 200) {
            throw new IOException("Peppol BIS generation failed with HTTP " + response.statusCode() + ".");
        }
        Path output = Path.of("peppol-" + type + ".xml");
        Files.write(output, response.body());
        System.out.println("Generated " + output);
    }
}
