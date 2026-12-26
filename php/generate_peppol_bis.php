<?php
$type = $argv[1] ?? '380';
if (!in_array($type, ['380', '381'], true) || $argc > 2) {
    throw new InvalidArgumentException('Usage: php php/generate_peppol_bis.php [380|381]');
}
$apiKey = getenv('EUINVOICE_API_KEY');
if ($apiKey === false || $apiKey === '') {
    throw new RuntimeException('Set EUINVOICE_API_KEY before running this example.');
}
$invoice = file_get_contents(__DIR__ . '/../invoice-peppol-' . $type . '.json');
if ($invoice === false) {
    throw new RuntimeException('Could not read the Peppol BIS fixture.');
}
$baseUrl = rtrim(getenv('EUINVOICE_API_BASE_URL') ?: 'https://euinvoiceapi.com', '/');
$curl = curl_init($baseUrl . '/v1/markets/be/invoices/generate/peppol-bis/xml');
curl_setopt_array($curl, [
    CURLOPT_POST => true,
    CURLOPT_POSTFIELDS => $invoice,
    CURLOPT_HTTPHEADER => ['X-API-Key: ' . $apiKey, 'Content-Type: application/json'],
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_TIMEOUT => 30,
]);
$xml = curl_exec($curl);
$status = curl_getinfo($curl, CURLINFO_RESPONSE_CODE);
if ($xml === false) {
    throw new RuntimeException('Could not complete the Peppol BIS request.');
}
if ($status !== 200) {
    throw new RuntimeException('Peppol BIS generation failed with HTTP ' . $status . '.');
}
$output = 'peppol-' . $type . '.xml';
if (file_put_contents($output, $xml) === false) {
    throw new RuntimeException('Could not write the generated XML.');
}
echo "Generated $output\n";
