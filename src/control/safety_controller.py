def decision(*,demo_model,link_ok,obstacle_clear,operator_authorized):
    # Prototype always inhibits physical motion and suppression.
    return {'motion_enabled':False,'suppression_enabled':False,'reason':'prototype interlock'}
