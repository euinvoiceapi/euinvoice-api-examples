<?php
$apiKey = getenv('EUINVOICE_API_KEY');
if ($apiKey === false || $apiKey === '') {
    throw new RuntimeException('Set EUINVOICE_API_KEY before running this example.');
}

$invoice = file_get_contents(__DIR__ . '/../invoice.json');
if ($invoice === false) {
    throw new RuntimeException('Could not read the example invoice.json.');
}

$baseUrl = rtrim(getenv('EUINVOICE_API_BASE_URL') ?: 'https://euinvoiceapi.com', '/');
$curl = curl_init($baseUrl . '/v1/markets/de/invoices/generate/zugferd');
curl_setopt_array($curl, [
    CURLOPT_POST => true,
    CURLOPT_POSTFIELDS => $invoice,
    CURLOPT_HTTPHEADER => [
        'X-API-Key: ' . $apiKey,
        'Content-Type: application/json',
    ],
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_TIMEOUT => 30,
]);

$pdf = curl_exec($curl);
$status = curl_getinfo($curl, CURLINFO_RESPONSE_CODE);
if ($pdf === false) {
    $error = curl_error($curl);
    curl_close($curl);
    throw new RuntimeException('Request failed: ' . $error);
}
curl_close($curl);

if ($status < 200 || $status >= 300) {
    throw new RuntimeException('ZUGFeRD generation failed with HTTP ' . $status . '.');
}
if (file_put_contents('invoice-zugferd.pdf', $pdf) === false) {
    throw new RuntimeException('Could not write invoice-zugferd.pdf.');
}

echo "Generated invoice-zugferd.pdf\n";
