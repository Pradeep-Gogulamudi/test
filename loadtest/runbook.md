## Locust.io Load Testing Framework

Simple load tests can be defined using the locust framework and run from your local machine or run from GCP
The test is defined in fairly simple python syntax loaded by the locust master container and the job of running the tests is delegated to the worker.

#### Writing tests

Information on writing load tests can be found here https://docs.locust.io/en/stable/writing-a-locustfile.html for the most part we will just hit each endpoint with similar load, 
it is possible to perform more advanced tasks such as logging in to systems and checking that response text comes back as expected.

#### When to use

A Load test configuration should be defined for the internet or external domain facing endpoints of each domain and should be run in line with client load specifications.
They should be used to check autoscaling systems functionality.

#### How to use

You will need Docker and Docker Compose installed on your local machine.  To start a local test instance just run:
```
docker compose up
```
in the loadtest folder of choice.

When compose is up goto `localhost:8089` in your browser and then enter the endpoint address you would like to test to begin the loadtest.



