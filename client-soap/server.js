const express = require("express");
const path = require("path");

const app = express();
const PORT = 3000;

const SOAP_URL =
  "http://webservices.oorsprong.org/websamples.countryinfo/countryinfoservice.wso";

app.use(express.text({ type: "text/plain" }));
app.use(express.static(path.join(__dirname, "public")));

app.post("/soap", async (req, res) => {
  try {
    const countryCode = (req.body || "").trim().toUpperCase();

    if (!/^[A-Z]{2}$/.test(countryCode)) {
      return res.status(400).send("Invalid country code");
    }

    // FullCountryInfo SOAP request
    const soapRequest = `<?xml version="1.0" encoding="utf-8"?>
<soap:Envelope
  xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/"
  xmlns:web="http://www.oorsprong.org/websamples.countryinfo">
  <soap:Body>
    <web:FullCountryInfo>
      <web:sCountryISOCode>${countryCode}</web:sCountryISOCode>
    </web:FullCountryInfo>
  </soap:Body>
</soap:Envelope>`;

    console.log("SOAP REQUEST:");
    console.log(soapRequest);

    // Call external SOAP service
    const response = await fetch(SOAP_URL, {
      method: "POST",
      headers: {
        "Content-Type": "text/xml; charset=utf-8"
      },
      body: soapRequest
    });

    const xmlResponse = await response.text();

    console.log("HTTP STATUS:", response.status);
    console.log("SOAP RESPONSE:");
    console.log(xmlResponse);

    res.status(response.status);
    res.type("text/xml");
    res.send(xmlResponse);

  } catch (error) {
    console.error("SOAP ERROR:", error);
    res.status(500).send(error.message);
  }
});

app.listen(PORT, () => {
  console.log(`Server running at http://localhost:${PORT}`);
});
