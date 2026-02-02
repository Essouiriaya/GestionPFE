#type: ignore
from odoo import models, fields, api

class Enseignant(models.Model):
    _name = 'gestion_pfe.enseignant'
    _description = 'Enseignant encadrant'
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
    specialite = fields.Char(string='Spécialité')
    disponibilite = fields.Boolean(string='Disponible', default=True)

    user_id = fields.Many2one('res.users', string='Compte Utilisateur', required=True)

    departement_id = fields.Many2one('gestion_pfe.departement', string='Département')
    stage_ids = fields.One2many('gestion_pfe.stage', 'encadrant_id', string='Stages encadrés')
    stage_count = fields.Integer(string='Nombre de stages', compute='_compute_stage_count')

    @api.depends('stage_ids')
    def _compute_stage_count(self):
        for record in self:
            record.stage_count = len(record.stage_ids)
    
    def action_view_stages(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Stages encadrés',
            'res_model': 'gestion_pfe.stage',
            'view_mode': 'tree,form',
            'domain': [('encadrant_id', '=', self.id)],
            'context': {'default_encadrant_id': self.id}
        }
    
    _sql_constraints = [
        ('email_unique',
         'UNIQUE(email)',
         "Un autre utilisateur utilise déjà cet email.")
    ]