from marshmallow import Schema, fields, validate


class PlannerGenerateSchema(Schema):
    days = fields.Int(required=True, validate=validate.Range(min=1, max=14))
    start_date = fields.Date(required=True)
    start_time = fields.Time(required=True)
    end_time = fields.Time(required=True)
    budget_bob = fields.Float(required=True, validate=validate.Range(min=0))
    interests = fields.List(fields.Str(), load_default=list)
    tourism_type = fields.Str(load_default=None, allow_none=True)
    use_ai_explanations = fields.Bool(load_default=False)
    save = fields.Bool(load_default=False)
