<?php
$apiKey = getenv('EUINVOICE_API_KEY');
if ($apiKey === false || $apiKey === '') {
    throw new RuntimeException('Set EUINVOICE_API_KEY before running this example.');
}

$invoice = file_get_contents(__DIR__ . '/../invoice-factur-x.json');
if ($invoice === false) {
    throw new RuntimeException('Could not read the example invoice-factur-x.json.');
}

$baseUrl = rtrim(getenv('EUINVOICE_API_BASE_URL') ?: 'https://euinvoiceapi.com', '/');
$curl = curl_init($baseUrl . '/v1/markets/fr/invoices/generate/factur-x/pdf');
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
    throw new RuntimeException('Could not complete the Factur-X PDF request.');
}
if ($status !== 200) {
    throw new RuntimeException('Factur-X PDF generation failed with HTTP ' . $status . '.');
}
if (file_put_contents('factur-x.pdf', $pdf) === false) {
    throw new RuntimeException('Could not write factur-x.pdf.');
}

echo "Generated factur-x.pdf\n";
