const form = document.getElementById("countryForm");
const result = document.getElementById("result");

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const code = document
    .getElementById("countryCode")
    .value
    .trim()
    .toUpperCase();

  if (!/^[A-Z]{2}$/.test(code)) {
    result.textContent = "Please enter a valid ISO country code.";
    return;
  }

  try {
    result.textContent = "Loading complete country information...";

    // Send country code to Node.js
    const response = await fetch("/soap", {
      method: "POST",
      headers: {
        "Content-Type": "text/plain"
      },
      body: code
    });

    const xml = await response.text();

    if (!response.ok) {
      result.textContent = "HTTP Error: " + response.status + "\n" + xml;
      return;
    }

    // Parse SOAP XML
    const xmlDoc = new DOMParser().parseFromString(
      xml,
      "text/xml"
    );

    // Find FullCountryInfoResult
    const countryInfo = xmlDoc.getElementsByTagNameNS(
      "http://www.oorsprong.org/websamples.countryinfo",
      "FullCountryInfoResult"
    )[0];

    if (!countryInfo) {
      result.textContent = "Country information not found.";
      return;
    }

    // Read XML elements regardless of namespace prefix
    function getValue(parent, name) {
      return parent.getElementsByTagNameNS(
        "http://www.oorsprong.org/websamples.countryinfo",
        name
      )[0]?.textContent.trim() || "Not available";
    }

    const countryName = getValue(countryInfo, "sName");
    const capital = getValue(countryInfo, "sCapitalCity");
    const isoCode = getValue(countryInfo, "sISOCode");
    const phoneCode = getValue(countryInfo, "sPhoneCode");
    const continent = getValue(countryInfo, "sContinentCode");
    const currency = getValue(countryInfo, "sCurrencyISOCode");
    const flag = getValue(countryInfo, "sCountryFlag");

    // Get all languages
    const languageNodes = countryInfo.getElementsByTagNameNS(
      "http://www.oorsprong.org/websamples.countryinfo",
      "tLanguage"
    );

    const languages = Array.from(languageNodes).map(language => {
      const languageCode = getValue(language, "sISOCode");
      const languageName = getValue(language, "sName");
      return `${languageName} (${languageCode})`;
    });

    // Clear previous results
    result.innerHTML = "";

    // Create country information card
    const card = document.createElement("div");
    card.className = "result-box";

    const title = document.createElement("h2");
    title.textContent = countryName;
    card.appendChild(title);

    // Display flag
    if (flag !== "Not available") {
      const image = document.createElement("img");
      image.src = flag;
      image.alt = countryName + " flag";
      image.style.width = "150px";
      image.style.marginBottom = "15px";
      card.appendChild(image);
    }

    // Display country details
    const details = [
      ["Country name", countryName],
      ["ISO country code", isoCode],
      ["Capital city", capital],
      ["Telephone code", "+" + phoneCode],
      ["Continent code", continent],
      ["Currency code", currency],
      ["Languages", languages.length ? languages.join(", ") : "Not available"]
    ];

    details.forEach(([label, value]) => {
      const paragraph = document.createElement("p");
      const strong = document.createElement("strong");
      strong.textContent = label + ": ";
      paragraph.append(strong, document.createTextNode(value));
      card.appendChild(paragraph);
    });

    result.appendChild(card);

  } catch (error) {
    result.textContent = "Error: " + error.message;
  }
});
