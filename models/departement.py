#type: ignore
from odoo import models, fields

class Departement(models.Model):
    _name = 'gestion_pfe.departement'
    _description = 'Département académique'
    _rec_name = 'nom'

    nom = fields.Char(string='Nom du Département', required=True)
    chef_id = fields.Many2one('gestion_pfe.enseignant', string='Chef de Département')
    
    # Relations One2many
    enseignant_ids = fields.One2many('gestion_pfe.enseignant', 'departement_id', string='Enseignants')
    filiere_ids = fields.One2many('gestion_pfe.filiere', 'departement_id', string='Filières gérées')