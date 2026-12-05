const soap = require("soap");

const wsdlUrl =
  "http://webservices.oorsprong.org/websamples.countryinfo/CountryInfoService.wso?WSDL";

async function main() {
  try {
    console.log("Connexion au service SOAP Country Information Service...");
    const client = await soap.createClientAsync(wsdlUrl);

    console.log("Connexion réussie.");
    console.log("\nOpérations disponibles :");
    console.log(client.describe());

    // Test 1 : liste des continents
    const [continents] =
      await client.ListOfContinentsByNameAsync({});
    console.log("\nListe des continents :");
    console.log(continents);

    // Test 2 : code ISO de la Tunisie
    const [isoCode] = await client.CountryISOCodeAsync({
      sCountryName: "Tunisia"
    });
    console.log("\nCode ISO de la Tunisie :");
    console.log(isoCode);

    // Test 3 : capitale de la Tunisie
    const [capital] = await client.CapitalCityAsync({
      sCountryISOCode: "TN"
    });
    console.log("\nCapitale de la Tunisie :");
    console.log(capital);

    // Test 4 : devise de la Tunisie
    const [currency] = await client.CountryCurrencyAsync({
      sCountryISOCode: "TN"
    });
    console.log("\nDevise de la Tunisie :");
    console.log(currency);

    // Test 5 : informations complètes sur la Tunisie
    const [countryInfo] = await client.FullCountryInfoAsync({
      sCountryISOCode: "TN"
    });
    console.log("\nInformations complètes sur la Tunisie :");
    console.log(countryInfo);

  } catch (error) {
    console.error("Erreur lors de l’appel du service SOAP :");
    console.error(error.message || error);
  }
}

main();
