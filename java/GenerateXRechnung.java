import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;

public class GenerateXRechnung {
    public static void main(String[] args) throws IOException, InterruptedException {
        String apiKey = System.getenv("EUINVOICE_API_KEY");
        if (apiKey == null || apiKey.isBlank()) {
            throw new IllegalStateException("Set EUINVOICE_API_KEY before running this example.");
        }

        String baseUrl = System.getenv().getOrDefault(
            "EUINVOICE_API_BASE_URL",
            "https://euinvoiceapi.com"
        );
        while (baseUrl.endsWith("/")) {
            baseUrl = baseUrl.substring(0, baseUrl.length() - 1);
        }
        Path invoicePath = Path.of("invoice.json");
        HttpRequest request = HttpRequest.newBuilder()
            .uri(URI.create(
                baseUrl + "/v1/markets/de/invoices/generate/xrechnung?syntax=ubl"
            ))
            .timeout(Duration.ofSeconds(30))
            .header("X-API-Key", apiKey)
            .header("Content-Type", "application/json")
            .POST(HttpRequest.BodyPublishers.ofFile(invoicePath))
            .build();

        HttpResponse<byte[]> response = HttpClient.newHttpClient().send(
            request,
            HttpResponse.BodyHandlers.ofByteArray()
        );

        if (response.statusCode() < 200 || response.statusCode() >= 300) {
            throw new IOException(
                "XRechnung generation failed with HTTP " + response.statusCode() + "."
            );
        }

        Files.write(Path.of("invoice.xml"), response.body());
        System.out.println("Generated invoice.xml");
    }
}
