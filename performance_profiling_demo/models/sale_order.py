from odoo import models, fields, api
import cProfile
import pstats
import io
import logging
import functools


_logger = logging.getLogger(__name__)

def profile_function(func):
    """
    Decorator to profile specific methods using Python's built-in profiler.
    Prints the time taken by each function, number of calls,
    and cumulative execution time.
    """

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        profiler = cProfile.Profile()
        profiler.enable()
        result = func(*args, **kwargs)
        profiler.disable()
        stream = io.StringIO()
        stats = pstats.Stats(profiler, stream=stream).sort_stats('cumulative')
        stats.print_stats(20)

        _logger.info(f"\n--- cProfile output for {func.__name__} ---")
        _logger.info("\n" + stream.getvalue())
        _logger.info("------------------------------------------\n")
        print('Hlooooo',stream.getvalue())
        return result
    return wrapper


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    profiling_test_value = fields.Integer(compute='_compute_profiling_test_value')

    @profile_function
    def action_confirm(self):
        """
        Profiles the action_confirm method using python's built-in cProfile
        to see which internal functions are taking the most time as mentioned in the blog.
        """
        print('conf')
        # print(self.profiling_test_value)
        return super().action_confirm()

    # @profile
    # def _compute_profiling_test_value(self):
    #     """
    #     Profiles standard ORM requests with Odoo's built-in @profile decorator.
    #     This helps identify N+1 query patterns as mentioned in the blog.
    #     Usage: Requires running Odoo with `--dev=profile` flag.
    #     """
    #     for record in self:
    #         # Demonstration of the N+1 query problem logic from the blog
    #         record.profiling_test_value = self.env['res.partner'].search_count([])
