from odoo import _, models, fields
from collections import defaultdict
from odoo.tools.sql import SQL

class CustomPartnerLedgerReport(models.AbstractModel):
    _inherit = 'account.partner.ledger.report.handler'

    # def _build_partner_lines(self, report, options, level_shift=0):
    #     lines, totals_by_column_group = super()._build_partner_lines(report, options, level_shift=level_shift)
    #     lines = [line for line in lines if line is not None]
    #     return lines, totals_by_column_group

    def _get_aml_values(self, options, partner_ids, offset=0, limit=None):
        rslt = {partner_id: [] for partner_id in partner_ids}

        partner_ids_wo_none = [x for x in partner_ids if x]
        directly_linked_aml_partner_clauses = []
        indirectly_linked_aml_partner_clause = SQL('aml_with_partner.partner_id IS NOT NULL')
        if None in partner_ids:
            directly_linked_aml_partner_clauses.append(SQL('account_move_line.partner_id IS NULL'))
        if partner_ids_wo_none:
            directly_linked_aml_partner_clauses.append(
                SQL('account_move_line.partner_id IN %s', tuple(partner_ids_wo_none)))
            indirectly_linked_aml_partner_clause = SQL('aml_with_partner.partner_id IN %s', tuple(partner_ids_wo_none))
        directly_linked_aml_partner_clause = SQL('(%s)', SQL(' OR ').join(directly_linked_aml_partner_clauses))

        queries = []
        journal_name = self.env['account.journal']._field_to_sql('journal', 'name')
        report = self.env.ref('account_reports.partner_ledger_report')
        additional_columns = self._get_additional_column_aml_values()
        additional_columns = SQL("%s%s", additional_columns, SQL("account_move_line.amount_residual,\n"))
        additional_columns = SQL("%s%s", additional_columns,
                                 SQL("account_move.customer_po_id,\n"))  # Add customer_po_id

        order_by = self._get_order_by_aml_values()

        for column_group_key, group_options in report._split_options_per_column_group(options).items():
            # group_options.pop('partner_ids', None)
            query = report._get_report_query(group_options, 'strict_range')
            account_alias = query.left_join(lhs_alias='account_move_line', lhs_column='account_id',
                                            rhs_table='account_account', rhs_column='id', link='account_id')
            account_code = self.env['account.account']._field_to_sql(account_alias, 'code', query)
            account_name = self.env['account.account']._field_to_sql(account_alias, 'name')

            # Directly linked AMLs
            queries.append(SQL(
                '''
                SELECT
                    account_move_line.id,
                    COALESCE(account_move_line.date_maturity, account_move_line.date) AS date_maturity,
                    account_move_line.name,
                    account_move_line.ref,
                    account_move_line.parent_state,
                    account_move_line.company_id,
                    account_move_line.account_id,
                    account_move_line.payment_id,
                    account_move_line.partner_id,
                    account_move_line.currency_id,
                    account_move_line.amount_currency,
                    account_move_line.matching_number,
                    account_move_line.no_followup,
                    %(additional_columns)s
                    COALESCE(account_move_line.invoice_date, account_move_line.date) AS invoice_date,
                    %(debit_select)s AS debit,
                    %(credit_select)s AS credit,
                    %(balance_select)s AS amount,
                    %(balance_select)s AS balance,
                    account_move.name AS move_name,
                    account_move.move_type AS move_type,
                    %(account_code)s AS account_code,
                    %(account_name)s AS account_name,
                    journal.code AS journal_code,
                    %(journal_name)s AS journal_name,
                    %(column_group_key)s AS column_group_key,
                    'directly_linked_aml' AS key,
                    0 AS partial_id,
                    account_move.customer_po_id AS customer_po_id
                FROM %(table_references)s
                JOIN account_move ON account_move.id = account_move_line.move_id
                %(currency_table_join)s
                LEFT JOIN res_company company ON company.id = account_move_line.company_id
                LEFT JOIN res_partner partner ON partner.id = account_move_line.partner_id
                LEFT JOIN account_journal journal ON journal.id = account_move_line.journal_id
                WHERE %(search_condition)s AND %(directly_linked_aml_partner_clause)s
                --AND (account_move_line.amount_residual != 0 OR account_move_line.amount_residual IS NULL)
                ORDER BY %(order_by)s
                ''',
                additional_columns=SQL(additional_columns),
                debit_select=report._currency_table_apply_rate(SQL("account_move_line.debit")),
                credit_select=report._currency_table_apply_rate(SQL("account_move_line.credit")),
                balance_select=report._currency_table_apply_rate(SQL("account_move_line.balance")),
                account_code=account_code,
                account_name=account_name,
                journal_name=journal_name,
                column_group_key=column_group_key,
                table_references=query.from_clause,
                currency_table_join=report._currency_table_aml_join(group_options),
                search_condition=query.where_clause,
                directly_linked_aml_partner_clause=directly_linked_aml_partner_clause,
                order_by=order_by,
            ))

            # Indirectly linked AMLs
            queries.append(SQL(
                '''
                SELECT
                    account_move_line.id,
                    COALESCE(account_move_line.date_maturity, account_move_line.date) AS date_maturity,
                    account_move_line.name,
                    account_move_line.ref,
                    account_move_line.parent_state,
                    account_move_line.company_id,
                    account_move_line.account_id,
                    account_move_line.payment_id,
                    aml_with_partner.partner_id,
                    account_move_line.currency_id,
                    account_move_line.amount_currency,
                    account_move_line.matching_number,
                    account_move_line.no_followup,
                    %(additional_columns)s
                    COALESCE(account_move_line.invoice_date, account_move_line.date) AS invoice_date,
                    %(debit_select)s AS debit,
                    %(credit_select)s AS credit,
                    %(balance_select)s AS amount,
                    %(balance_select)s AS balance,
                    account_move.name AS move_name,
                    account_move.move_type AS move_type,
                    %(account_code)s AS account_code,
                    %(account_name)s AS account_name,
                    journal.code AS journal_code,
                    %(journal_name)s AS journal_name,
                    %(column_group_key)s AS column_group_key,
                    'indirectly_linked_aml' AS key,
                    partial.id AS partial_id,
                    NULL AS customer_po_id
                FROM %(table_references)s
                    %(currency_table_join)s,
                    account_partial_reconcile partial,
                    account_move,
                    account_move_line aml_with_partner,
                    account_journal journal
                WHERE
                    (account_move_line.id = partial.debit_move_id OR account_move_line.id = partial.credit_move_id)
                    AND account_move_line.partner_id IS NULL
                    AND account_move.id = account_move_line.move_id
                    AND (aml_with_partner.id = partial.debit_move_id OR aml_with_partner.id = partial.credit_move_id)
                    AND %(indirectly_linked_aml_partner_clause)s
                    AND journal.id = account_move_line.journal_id
                    AND %(account_alias)s.id = account_move_line.account_id
                    AND %(search_condition)s
                    AND partial.max_date BETWEEN %(date_from)s AND %(date_to)s
                    --AND (account_move_line.amount_residual != 0 OR account_move_line.amount_residual IS NULL)
                ORDER BY %(order_by)s
                ''',
                additional_columns=SQL(additional_columns),
                debit_select=report._currency_table_apply_rate(
                    SQL("CASE WHEN aml_with_partner.balance > 0 THEN 0 ELSE partial.amount END")),
                credit_select=report._currency_table_apply_rate(
                    SQL("CASE WHEN aml_with_partner.balance < 0 THEN 0 ELSE partial.amount END")),
                balance_select=report._currency_table_apply_rate(
                    SQL("-SIGN(aml_with_partner.balance) * partial.amount")),
                account_code=account_code,
                account_name=account_name,
                journal_name=journal_name,
                column_group_key=column_group_key,
                table_references=query.from_clause,
                currency_table_join=report._currency_table_aml_join(group_options),
                indirectly_linked_aml_partner_clause=indirectly_linked_aml_partner_clause,
                account_alias=SQL.identifier(account_alias),
                search_condition=query.where_clause,
                date_from=group_options['date']['date_from'],
                date_to=group_options['date']['date_to'],
                order_by=order_by,
            ))

        query = SQL(" UNION ALL ").join(SQL("(%s)", q) for q in queries)

        if offset:
            query = SQL('%s OFFSET %s', query, offset)

        if limit:
            query = SQL('%s LIMIT %s', query, limit)

        self._cr.execute(query)
        results = self._cr.dictfetchall()

        # Compute total due per partner
        partner_due = defaultdict(float)
        for row in results:
            partner_id = row.get('partner_id')
            if partner_id is not None:
                partner_due[partner_id] += row.get('amount_residual') or 0.0

        # Fill results with partner_total_due
        for row in results:
            partner_id = row.get('partner_id')
            row['partner_total_due'] = partner_due.get(partner_id, 0.0)

            if row['key'] == 'indirectly_linked_aml':
                if partner_id in rslt:
                    rslt[partner_id].append(row)
                if None in rslt:
                    rslt[None].append({
                        **row,
                        'debit': row['credit'],
                        'credit': row['debit'],
                        'amount': row['credit'] - row['debit'],
                        'balance': -row['balance'],
                    })
            else:
                rslt[partner_id].append(row)

        return rslt

    def _get_report_line_partners(self, options, partner, partner_values, level_shift=0):
        company_currency = self.env.company.currency_id
        partner_data = next(iter(partner_values.values()))
        unfoldable = not company_currency.is_zero(partner_data.get('debit', 0) or partner_data.get('credit', 0))
        column_values = []
        report = self.env['account.report'].browse(options['report_id'])

        # Initialize residual_amount
        residual_amount = 0.0

        # Only calculate residual amount if partner exists
        if partner:
            domain = [
                ('partner_id', '=', partner.id),
                ('parent_state', '=', 'posted'),
                ('account_id.account_type', 'in', ('asset_receivable', 'liability_payable')),
                ('amount_residual', '!=', 0),
            ]
            if options.get('date'):
                domain += [
                    ('date', '<=', options['date']['date_to']),
                    '|',
                    ('date_maturity', '=', False),
                    ('date_maturity', '<=', options['date']['date_to']),
                ]

            for line in self.env['account.move.line'].search(domain):
                residual_amount += line.amount_residual

        # If residual amount is zero, return None to exclude this line
        # if company_currency.is_zero(residual_amount):
        #     return None

        # Store the residual amount for the total calculation
        if 'partner_residuals' not in options:
            options['partner_residuals'] = []
        options['partner_residuals'].append(residual_amount)

        for column in options['columns']:
            col_expr_label = column['expression_label']
            if col_expr_label == 'amount_residual':
                value = residual_amount if partner else None
            else:
                value = None if options.get('hide_partner_totals') else partner_values[column['column_group_key']].get(
                    col_expr_label)

            column_values.append(report._build_column_dict(value, column, options=options))

        line_id = report._get_generic_line_id('res.partner', partner.id) if partner else report._get_generic_line_id(
            'res.partner', None, markup='no_partner')

        return {
            'id': line_id,
            'name': partner.name if partner else self._get_no_partner_line_label(),
            'columns': column_values,
            'level': 1 + level_shift,
            'trust': partner.trust if partner else None,
            'unfoldable': unfoldable,
            'unfolded': line_id in options['unfolded_lines'] or options['unfold_all'],
            'expand_function': '_report_expand_unfoldable_line_partner_ledger',
        }

    def _get_report_line_total(self, options, totals_by_column_group):
        column_values = []
        report = self.env['account.report'].browse(options['report_id'])

        # Get the stored residual amounts from partner lines
        residual_amounts = options.get('partner_residuals', [])

        # Calculate the total residual amount
        total_residual = sum(residual_amounts)

        # Build column values
        for column in options['columns']:
            col_expr_label = column['expression_label']

            if col_expr_label == 'amount_residual':
                # Use our calculated total residual
                column_values.append(report._build_column_dict(total_residual, column, options=options))
            else:
                col_value = totals_by_column_group[column['column_group_key']].get(col_expr_label)
                column_values.append(report._build_column_dict(col_value, column, options=options))

        return {
            'id': report._get_generic_line_id(None, None, markup='total'),
            'name': _('Total'),
            'level': 1,
            'columns': column_values,
        }