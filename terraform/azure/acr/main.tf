variable "registry_name"  { default = "avantipocreg" }
variable "location"       { default = "uksouth" }
variable "resource_group" { default = "avanti-poc-rg" }
variable "sku"            { default = "Standard" }
variable "environment"    { default = "dev" }

resource "azurerm_container_registry" "acr" {
  name                = "${var.registry_name}${var.environment}"
  resource_group_name = var.resource_group
  location            = var.location
  sku                 = var.sku
  admin_enabled       = false
  tags                = { Project = "avanti-poc", Env = var.environment }
}

output "login_server" { value = azurerm_container_registry.acr.login_server }
output "registry_id"  { value = azurerm_container_registry.acr.id }
