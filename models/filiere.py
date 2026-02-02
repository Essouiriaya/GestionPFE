#type: ignore
from odoo import models, fields

class Filiere(models.Model):
    _name = 'gestion_pfe.filiere'
    _description = 'Filière d’études'
    _rec_name = 'nom'

    nom = fields.Char(string='Nom de la Filière', required=True)
    code = fields.Char(string='Code')
    
    departement_id = fields.Many2one('gestion_pfe.departement', string='Département Responsable')
    etudiant_ids = fields.One2many('gestion_pfe.etudiant', 'filiere_id', string='Étudiants')