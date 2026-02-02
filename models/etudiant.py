#type: ignore
from odoo import models, fields, api

class Etudiant(models.Model):
    _name = 'gestion_pfe.etudiant'
    _description = 'Étudiant'
    _rec_name = 'name'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    nom = fields.Char(string='Nom', required=True)
    prenom = fields.Char(string='Prénom', required=True)
    
    name = fields.Char(string='Nom Complet', compute='_compute_name', store=True, readonly=True)

    @api.depends('nom', 'prenom')
    def _compute_name(self):
        for record in self:
            record.name = f"{record.prenom} {record.nom}"

    email = fields.Char(string='Email')
    user_id = fields.Many2one('res.users', string='Compte Utilisateur', required=True)

    filiere_id = fields.Many2one('gestion_pfe.filiere', string='Filière', required=True)
    stage_ids = fields.One2many('gestion_pfe.stage', 'etudiant_id', string='Stages')
    
    _sql_constraints = [
        ('email_unique',
         'UNIQUE(email)',
         "Un autre utilisateur utilise déjà cet email.")
    ]