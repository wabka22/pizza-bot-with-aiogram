def get_handlers():
    from bot.handlers.message_start import router as r1
    from bot.handlers.pizza_selection import router as r2
    from bot.handlers.size_selection import router as r3
    from bot.handlers.drink_selectio import router as r4
    from bot.handlers.order_approval_approved import router as r5
    from bot.handlers.order_approval_restart import router as r6
    from bot.handlers.pre_checkout_query import router as r7
    from bot.handlers.successful_payment import router as r8

    return [r1, r2, r3, r4, r5, r6, r7, r8]
