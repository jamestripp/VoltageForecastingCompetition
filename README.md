# Supergen Energy Networks: Voltage Forecasting Competition

This repository contains some basic utilities and an example to help teams get started with the Supergen Energy Networks Voltage Forecasting Competition. Full details of the competition can be found [here]().

## Downloading data

You can download data via the [UK Power Networks Open Data Portal](https://ukpowernetworks.opendatasoft.com/pages/home/). You will need to create an account on the UK Power Networks, log in, click on your profile in the top right, then API keys and click Generate a new API key and create an API key.

Place that API key in a file called .env containing your API key as a variable called UKPN-API_KEY.

```
UKPN_API_KEY=your_actual_api_key_here
```

UKPN provide a Python package for downloading data called [UKPyN](https://pypi.org/project/ukpyn/). Instructions for installing the package are [here](https://github.com/UKPN-DSO/ukpyn). One method is using a utility called uv and the instructions are below, where we install uv, create a virtual environment, then install ukpyn within that virtual environment.

```
pip3 install uv
uv venv
source .venv/bin/activate
uv pip install ukpyn
```

There are several examples showing how to use the UKPyN portal to download data [here](https://ukpn-dso.github.io/ukpyn/tutorials/#before-running-notebooks) and you can find a basic example to verify your API key works in the verify_ukpyn_access.py file in this repository.