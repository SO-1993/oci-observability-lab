# Identity and permissions

## Dynamic group `tickets-vms` (Default domain)

    instance.compartment.id = '<tickets-lab OCID>'

## Policy `tickets-policy` (root compartment)

    Allow dynamic-group tickets-vms to use metrics in compartment tickets-lab
    Allow dynamic-group tickets-vms to use log-content in compartment tickets-lab
    Allow dynamic-group tickets-vms to read metrics in tenancy
    Allow dynamic-group tickets-vms to read compartments in tenancy
    Allow dynamic-group tickets-vms to read log-groups in tenancy
    Allow dynamic-group tickets-vms to read log-content in tenancy

The server authenticates as an **instance principal**, so no API keys are stored on it.