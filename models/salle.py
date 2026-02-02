#type: ignore
from odoo import models, fields

class Salle(models.Model):
    _name = 'gestion_pfe.salle'
    _description = 'Salle de soutenance'
    _rec_name = 'name'

    name = fields.Char(string='Nom de la salle', required=True)
    departement_id = fields.Many2one('gestion_pfe.departement', string='Département', required=True)
    capacite = fields.Integer(string='Capacité')
    equipements = fields.Text(string='Équipements')