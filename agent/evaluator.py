from algorithms.graphs import deserialize_result
from validators.mst import integrity, optimality


def evaluate(g, observation):
    if observation['status'] != 'ok':
        return dict(decision='Sin evidencia suficiente',reason=observation.get('message','Error de ejecución'),integrity=None,optimality=None)
    try:
        result = deserialize_result(observation['result'])
        a,b = integrity(g,result),optimality(g,result)
        return dict(decision='Aceptado' if a['valid'] and b['valid'] else 'Rechazado',integrity=a,optimality=b,
                    scope='Certifica esta instancia y tolerancia numérica; no prueba universalmente el programa.')
    except (ValueError,TypeError,KeyError,IndexError) as exc:
        return dict(decision='Rechazado',reason=f'Salida mal formada: {exc}',integrity=None,optimality=None)
