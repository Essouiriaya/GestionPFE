#type: ignore
from odoo import models, fields, api
from datetime import date, timedelta
from odoo.exceptions import ValidationError

class Stage(models.Model):
    _name = 'gestion_pfe.stage'
    _description = 'Stage PFE'
    _order = 'date_soutenance desc'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # CHAMPS BASIQUES
    titre = fields.Char(string='Titre du stage', required=True, tracking=True)
    theme = fields.Text(string='Thème', tracking=True)
    date_debut = fields.Date(string='Date de début')
    date_fin = fields.Date(string='Date de fin')
    
    # MODIFIÉ: Statut plus détaillé pour le cycle de vie
    statut = fields.Selection([
        ('brouillon', 'Brouillon'),
        ('propose', 'Proposé'),
        ('valide', 'Validé'),
        ('en_cours', 'En cours'),
        ('planifie', 'Planifié (Soutenance)'),
        ('soutenu', 'Soutenu'),
        ('archive', 'Archivé'),
    ], string='Statut', default='brouillon', tracking=True)

    etudiant_id = fields.Many2one('gestion_pfe.etudiant', string='Étudiant', required=True, tracking=True)
    filiere_id = fields.Many2one(related='etudiant_id.filiere_id', string='Filière', readonly=True, store=True)
    encadrant_id = fields.Many2one('gestion_pfe.enseignant', string='Encadrant', tracking=True)
    entreprise_id = fields.Many2one('gestion_pfe.entreprise', string='Entreprise')
    
    date_soutenance = fields.Datetime(string='Date et Heure de Soutenance', tracking=True)
   
    salle_id = fields.Many2one('gestion_pfe.salle', string='Salle de Soutenance', tracking=True)
    jury_ids = fields.Many2many('gestion_pfe.enseignant', 'stage_jury_rel', 'stage_id', 'enseignant_id', string='Membres du Jury (Rapporteurs)')
    note_finale = fields.Float(string='Note Finale', digits=(3, 2))
    
    encadrant_departement_id = fields.Many2one(
        'gestion_pfe.departement', 
        string="Département de l'Encadrant",
        related='encadrant_id.departement_id', 
        store=True, 
        readonly=True,
        help="Département du professeur encadrant, utilisé pour filtrer les membres du jury."
    )
    
    date_fin_soutenance = fields.Datetime(
        string="Fin de Soutenance",
        compute='_compute_date_fin_soutenance',
        store=True,
    )
    
    taux_avancement = fields.Float(
        string='Avancement (%)', 
        compute='_compute_taux_avancement', 
        store=True,
        group_operator="avg"
    )
    
    @api.depends('date_soutenance')
    def _compute_date_fin_soutenance(self):
        """ Calcule la date de fin de la soutenance (estimée à 45 minutes après le début). """
        DUREE_SOUTENANCE_MINUTES = 45 
        for record in self:
            if record.date_soutenance:
                record.date_fin_soutenance = record.date_soutenance + timedelta(minutes=DUREE_SOUTENANCE_MINUTES)
            else:
                record.date_fin_soutenance = False
    
    @api.depends('date_debut', 'date_fin', 'statut')
    def _compute_taux_avancement(self):
        """ Calcule le taux d'avancement du stage en fonction des dates. """
        today = date.today()
        for record in self:
            if record.statut == 'soutenu':
                record.taux_avancement = 100.0
            elif record.date_debut and record.date_fin and record.date_debut < record.date_fin:
                total_days = (record.date_fin - record.date_debut).days
                
                if today < record.date_debut:
                    elapsed_days = 0 
                else:
                    elapsed_days = (today - record.date_debut).days
                
                if total_days <= 0:
                    record.taux_avancement = 0.0
                elif elapsed_days >= total_days:
                    record.taux_avancement = 99.0 if record.statut == 'en_cours' else 100.0
                else:
                    record.taux_avancement = (elapsed_days / total_days) * 100
            else:
                record.taux_avancement = 0.0
    
    @api.constrains('date_debut', 'date_fin')
    def _check_dates_coherence(self):
        """ Vérifie que la date de fin est postérieure à la date de début. """
        for record in self:
            if record.date_debut and record.date_fin and record.date_fin < record.date_debut:
                raise ValidationError("La date de fin du stage doit être postérieure ou égale à la date de début.")
            
    def action_valider(self):
        """Change le statut du PFE à 'Validé'."""
        self.write({'statut': 'valide'})
        return True