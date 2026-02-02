#type: ignore
from odoo import models, fields

class Entreprise(models.Model):
    _name = 'gestion_pfe.entreprise'
    _description = 'Entreprise d’accueil'
    _rec_name = 'nom' 

    nom = fields.Char(string='Nom', required=True)
    adresse = fields.Char(string='Adresse')
    secteur = fields.Char(string='Secteur')
    contact = fields.Char(string='Contact')

    stage_ids = fields.One2many('gestion_pfe.stage', 'entreprise_id', string='Stages proposés')