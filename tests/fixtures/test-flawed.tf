terraform {
  required_version = ">= 1.5.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.100"
    }
  }
}

provider "azurerm" {
  features {}
}

# LOW: Missing standard governance tags (environment, owner, cost_center)
resource "azurerm_resource_group" "demo_rg" {
  name     = "rg-ai-review-demo"
  location = "eastus"
}

# HIGH: Public network access enabled, weak TLS, HTTP allowed, and anonymous blob access
resource "azurerm_storage_account" "demo_storage" {
  name                            = "staireviewdemo001"
  resource_group_name             = azurerm_resource_group.demo_rg.name
  location                        = azurerm_resource_group.demo_rg.location
  account_tier                    = "Standard"
  account_replication_type        = "LRS"
  min_tls_version                 = "TLS1_0"
  enable_https_traffic_only       = false
  public_network_access_enabled   = false
  allow_nested_items_to_be_public = true
}

resource "azurerm_virtual_network" "demo_vnet" {
  name                = "vnet-ai-review-demo"
  location            = azurerm_resource_group.demo_rg.location
  resource_group_name = azurerm_resource_group.demo_rg.name
  address_space       = ["10.0.0.0/16"]
}

# HIGH: Overly permissive NSG rule exposing SSH (22) and RDP (3389) to the entire internet
resource "azurerm_network_security_group" "demo_nsg" {
  name                = "nsg-ai-review-demo"
  location            = azurerm_resource_group.demo_rg.location
  resource_group_name = azurerm_resource_group.demo_rg.name

  security_rule {
    name                       = "AllowAllInboundAdmin"
    priority                   = 100
    direction                  = "Inbound"
    access                     = "Allow"
    protocol                   = "Tcp"
    source_port_range          = "*"
    destination_port_ranges    = ["22", "3389"]
    source_address_prefix      = "*"
    destination_address_prefix = "*"
  }
}

# MEDIUM: Key Vault allows public access, disables purge protection, and skips soft-delete safety
resource "azurerm_key_vault" "demo_kv" {
  name                          = "kv-ai-review-demo-001"
  location                      = azurerm_resource_group.demo_rg.location
  resource_group_name           = azurerm_resource_group.demo_rg.name
  tenant_id                     = "00000000-0000-0000-0000-000000000000"
  sku_name                      = "standard"
  purge_protection_enabled      = false
  public_network_access_enabled = false
}
