module.exports = {
    debug: true,
    logging: {
      format: 'combined',
      fileEnable: true,
    },
    hostname: 'http://localhost:3000',
    http: {
      port: 3000,
    },
    app: {
      name: 'vidaXL Order API - ACC',
    },
    elasticsearchDbServiceUrl: 'https://customer-services.vidaxl.beer/elasticsearch-db-service/api/elastic_search',
    mailer: {
      genesysService: 'ron.chi@vidaxl.com',
      from: 'no-reply@vidaxl.com',
      options: {
        host: 'smtp.office365.com',
        port: 587,
        secure: false,
        auth: {
          user: 'no-reply@vidaxl.com',
          pass: 'sw4tHinUg+fob_Es@1w8',
        },
        tls: {
          rejectUnauthorized: false,
        },
      },
    },
    emails: {
      NO_REPLY_EMAIL: 'noreply@vidaxl.com',
      ZENDESK_EMAIL: 'zendesk-sandbox@vidaxl.com',
      sendToZenDesk: true,
    },
    productServiceUrl: 'https://stock-service.vidaxl.beer/product/',
    customerPortalUrl: 'https://tracking.vidaxl.com/',
    corsWriteList: ['https://serviceportal.vidaxl.com'],
    esbSalesOfficesUri: 'https://op-services.vidaxl.org/sales-offices/v1/',
    esbInvoicesInterface: 'https://op-services.vidaxl.org/interfaces/invoice/list/ordernumber/',
    esbInvoicesDownloadInterface: 'https://op-services.vidaxl.org/interfaces/invoice/download/id/',
    downloadInvoiceKey: 'vidaXl-key',
    orderServiceDownloadUrl: 'https://cs-api.vidaxl.net/1/6e5e62e0735c927f01356628bbe0dc2d/orderservice/customerportal/invoices/:id/:key/_download',
    catalogServiceUrl: 'https://pc-services-cts.vidaxl.org/product-catalog-service/v1/product-catalog',
    useCatalogService: true,
    apmConfig: {
      serverUrl: 'https://vidaxl-2021.apm.europe-west1.gcp.cloud.es.io',
      secretToken: '0kbKvgbgH4MX2SsHp5',
    },
  };
