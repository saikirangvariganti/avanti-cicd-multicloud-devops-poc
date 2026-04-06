variable "vmss_name"       { default = "avanti-build-agents" }
variable "location"        { default = "uksouth" }
variable "resource_group"  { default = "avanti-poc-rg" }
variable "vm_sku"          { default = "Standard_D2s_v3" }
variable "instance_count"  { default = 2 }
variable "environment"     { default = "dev" }
variable "admin_username"  { default = "adminuser" }

resource "azurerm_linux_virtual_machine_scale_set" "build_agents" {
  name                = "${var.vmss_name}-${var.environment}"
  resource_group_name = var.resource_group
  location            = var.location
  sku                 = var.vm_sku
  instances           = var.instance_count
  admin_username      = var.admin_username

  admin_ssh_key {
    username   = var.admin_username
    public_key = "ssh-rsa PLACEHOLDER"
  }

  source_image_reference {
    publisher = "Canonical"
    offer     = "UbuntuServer"
    sku       = "22.04-LTS"
    version   = "latest"
  }

  os_disk {
    caching              = "ReadWrite"
    storage_account_type = "Premium_LRS"
  }

  custom_data = base64encode(<<-EOF
    #!/bin/bash
    apt-get update -y
    apt-get install -y docker.io python3-pip git
    systemctl start docker
    systemctl enable docker
  EOF
  )

  tags = { Project = "avanti-poc", Env = var.environment }
}

output "vmss_id" { value = azurerm_linux_virtual_machine_scale_set.build_agents.id }
