# Configuration of PWA

This Node/Vuejs application is configured at build.

Notable configuration settings below.

## src/environments/sprint.js

to configure for new system this should overwrite the existing config

```shell
export const config = {
  API_URL: 'http://varnish.webshops.svc.cluster.local/api/v1',
  CROSS_SELLING_API_URL: 'http://product-catalog-service.webshops.svc.cluster.local/',
  MY_ACCOUNT_IFRAME_URL: 'https://customerportal-customer-portal.vidaxlhome.beer/',
  ENV_NAME: 'sprint',
  TRUSTPILOT_ENABLE: true
}
```

### src/common/maps/stores.json

to allow routing to a specific language the ingress domain must be added to a locale

```shell
  "nl-NL": {
    "country": "Netherlands",
    "domains": [
      "webshop.vidaxl.beer"
    ],
    "VAT": 0.21
  },
```
