# PowerShell script to add category field to India SMS brands JSON
$jsonPath = "D:\Projects\HushUp-SMS-Registry\india-sms-brands.json"
$content = Get-Content $jsonPath -Raw
$data = $content | ConvertFrom-Json

# Categories map
$categories = @{
    'actfibernet'='Telecom'; 'adityabirlacapital'='Finance'; 'airindia'='Aviation'; 'airtel'='Telecom';
    'ajio'='E-commerce'; 'akasaair'='Aviation'; 'amazon'='E-commerce'; 'amex'='Finance'; 'apollo'='Healthcare';
    'axis'='Bank'; 'bajajfinserv'='Finance'; 'bankbazaar'='Finance'; 'bhim'='Payment'; 'bigbasket'='E-commerce';
    'blinkit'='E-commerce'; 'bluedart'='Logistics'; 'bob'='Bank'; 'bobcard'='Finance'; 'bsnl'='Telecom';
    'canara'='Bank'; 'canararobeco'='Finance'; 'cersai'='Finance'; 'citi'='Bank'; 'cleartrip'='Travel';
    'cowin'='Government'; 'cred'='Payment'; 'croma'='Retail'; 'davaindia'='Healthcare'; 'delhivery'='Logistics';
    'digilocker'='Government'; 'dominos'='Food'; 'dtdc'='Logistics'; 'epfo'='Government'; 'federal'='Bank';
    'freecharge'='Payment'; 'gailgas'='Energy'; 'goibibo'='Travel'; 'google'='Technology'; 'googlepay'='Payment';
    'groww'='Finance'; 'hdfc'='Bank'; 'hdfcergo'='Insurance'; 'hdfclife'='Insurance'; 'hdfcmf'='Finance';
    'healthians'='Healthcare'; 'healthkart'='Healthcare'; 'hotstar'='Media'; 'hsbc'='Bank'; 'icici'='Bank';
    'icicilombard'='Insurance'; 'iciciprumf'='Finance'; 'idfcfirst'='Bank'; 'incometax'='Government';
    'indianrailways'='Government'; 'indiapost'='Government'; 'indigo'='Aviation'; 'indusind'='Bank';
    'instagram'='Social Media'; 'irctc'='Government'; 'ixigo'='Travel'; 'jio'='Telecom'; 'justdial'='Services';
    'kfintech'='Finance'; 'kotak'='Bank'; 'lic'='Insurance'; 'licious'='Food'; 'linkedin'='Social Media';
    'makemytrip'='Travel'; 'meesho'='E-commerce'; 'mobikwik'='Payment'; 'mygov'='Government'; 'myntra'='E-commerce';
    'narayanahealth'='Healthcare'; 'netflix'='Media'; 'netmeds'='Healthcare'; 'nimbuspost'='Logistics';
    'nobrokerhood'='Real Estate'; 'nse'='Finance'; 'nykaa'='E-commerce'; 'ola'='Travel'; 'paytm'='Payment';
    'payzapp'='Payment'; 'pharmeasy'='Healthcare'; 'phonepe'='Payment'; 'pluxee'='Benefits'; 'pnb'='Bank';
    'poonawalla'='Finance'; 'protean'='Finance'; 'rapido'='Transport'; 'razorpay'='Payment'; 'redbus'='Travel';
    'samsungshop'='Technology'; 'sbi'='Bank'; 'sbicard'='Finance'; 'scapia'='Finance'; 'shadowfax'='Logistics';
    'snapdeal'='E-commerce'; 'sonyliv'='Media'; 'spicejet'='Aviation'; 'spotify'='Media'; 'swiggy'='Food';
    'tata1mg'='Healthcare'; 'tatacliq'='E-commerce'; 'telegram'='Messaging'; 'truecaller'='Services';
    'uber'='Transport'; 'uidai'='Government'; 'union'='Bank'; 'vi'='Telecom'; 'vishalmegamart'='Retail';
    'vistara'='Aviation'; 'whatsapp'='Messaging'; 'youtube'='Media'; 'zerodha'='Finance'; 'zomato'='Food';
    'zepto'='E-commerce'
}

# Add category field to each entry using Add-Member
foreach ($entry in $data.brands) {
    $entry | Add-Member -MemberType NoteProperty -Name "category" -Value $categories[$entry.key] -Force
}

$data.version = $data.version + 1
$data.updated = (Get-Date).ToString('yyyy-MM-dd')

$jsonOutput = $data | ConvertTo-Json -Depth 10 -Compress
Set-Content $jsonPath $jsonOutput
Write-Host "JSON updated successfully"