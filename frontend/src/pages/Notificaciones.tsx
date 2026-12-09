import { useEffect, useState } from 'react';
import {
    obtenerNotificaciones,
    marcarNotificacionLeida,
    marcarTodasLeidas,
} from '../services/notificacionesApi';
import type { Notificacion } from '../services/notificacionesApi';


// Identificar visualmente cada tipo de notificación.
const categorias: Record<string, string> = {
    compra_normal: 'Compra normal',
    compra_urgente: 'Compra urgente',
    incidencia_reportada: 'Nueva incidencia',
    informe_resolucion: 'Resolución de incidencia',
    reserva_liberada: 'Reserva liberada',
    cambio_parte: 'Uso de insumo registrado',
    umbral_minimo: 'Stock mínimo',
};


export default function Notificaciones() {
    const [notificaciones, setNotificaciones] = useState<Notificacion[]>([]);
    const [soloNoLeidas, setSoloNoLeidas] = useState(false);
    const [cargando, setCargando] = useState(true);
    const [procesando, setProcesando] = useState(false);
    const [error, setError] = useState('');

    // Cargar las notificaciones al ingresar a la pantalla.
    useEffect(() => {
        obtenerNotificaciones()
            .then(setNotificaciones)
            .catch(() => {
                setError('No se pudieron cargar las notificaciones.');
            })
            .finally(() => setCargando(false));
    }, []);

    const cantidadNoLeidas = notificaciones.filter(
        notificacion => !notificacion.leida
    ).length;

    const notificacionesVisibles = soloNoLeidas
        ? notificaciones.filter(notificacion => !notificacion.leida)
        : notificaciones;

    // Marcar una notificación como leída.
    async function leerNotificacion(id: number) {
        setError('');
        setProcesando(true);

        try {
            const actualizada = await marcarNotificacionLeida(id);

            setNotificaciones(anteriores =>
                anteriores.map(notificacion =>
                    notificacion.id === id
                        ? actualizada
                        : notificacion
                )
            );
        } catch {
            setError('No se pudo marcar la notificación como leída.');
        } finally {
            setProcesando(false);
        }
    }

    // Marcar todas las notificaciones como leídas.
    async function leerTodas() {
        setError('');
        setProcesando(true);

        try {
            await marcarTodasLeidas();

            setNotificaciones(anteriores =>
                anteriores.map(notificacion => ({
                    ...notificacion,
                    leida: true,
                }))
            );
        } catch {
            setError('No se pudieron marcar las notificaciones como leídas.');
        } finally {
            setProcesando(false);
        }
    }

    return (
        <main className="bg-surface px-3 py-6 text-on-surface sm:px-6 sm:py-8">
            <div className="mx-auto max-w-5xl space-y-5">

                <section className="rounded-xl bg-white p-5 shadow-sm sm:p-6">
                    <h1 className="text-2xl font-bold sm:text-3xl">
                        Notificaciones
                    </h1>

                    <p className="mt-2 text-on-surface-variant">
                        Consultá las novedades y alertas correspondientes a tu usuario.
                    </p>

                    <div className="mt-5 flex flex-wrap items-center justify-between gap-3">
                        <span className="rounded-lg bg-blue-50 px-3 py-2 font-semibold text-primary">
                            {cantidadNoLeidas} sin leer
                        </span>

                        <button
                            onClick={leerTodas}
                            disabled={cantidadNoLeidas === 0 || procesando || cargando}
                            className="min-h-12 rounded-lg bg-primary px-5 py-3 font-bold text-white hover:bg-[#004B76] disabled:cursor-not-allowed disabled:bg-slate-400"
                        >
                            Marcar todas como leídas
                        </button>
                    </div>
                </section>

                {/* Filtros de notificaciones */}
                <div className="flex gap-3">
                    <button
                        onClick={() => setSoloNoLeidas(false)}
                        className={`rounded-lg px-5 py-3 font-semibold ${
                            !soloNoLeidas
                                ? 'bg-primary text-white'
                                : 'bg-white text-primary'
                        }`}
                    >
                        Todas
                    </button>

                    <button
                        onClick={() => setSoloNoLeidas(true)}
                        className={`rounded-lg px-5 py-3 font-semibold ${
                            soloNoLeidas
                                ? 'bg-primary text-white'
                                : 'bg-white text-primary'
                        }`}
                    >
                        No leídas
                    </button>
                </div>

                {error && (
                    <div className="rounded-lg border border-red-300 bg-red-50 p-4 font-medium text-red-800">
                        {error}
                    </div>
                )}

                {cargando && (
                    <p className="rounded-xl bg-white p-5 shadow-sm">
                        Cargando notificaciones...
                    </p>
                )}

                {!cargando && !error && notificacionesVisibles.length === 0 && (
                    <div className="rounded-xl bg-white p-6 text-center shadow-sm">
                        {soloNoLeidas
                            ? 'No tenés notificaciones pendientes de lectura.'
                            : 'Todavía no tenés notificaciones.'}
                    </div>
                )}

                {/* Listado de notificaciones */}
                {notificacionesVisibles.map(notificacion => (
                    <article
                        key={notificacion.id}
                        className={`rounded-xl border-l-4 bg-white p-5 shadow-sm sm:p-6 ${
                            notificacion.tipo === 'compra_urgente'
                                ? 'border-red-500'
                                : notificacion.tipo === 'umbral_minimo'
                                    ? 'border-amber-500'
                                    : notificacion.leida
                                        ? 'border-slate-300'
                                        : 'border-primary'
                        }`}
                    >
                        <div className="flex flex-wrap items-center justify-between gap-2">
                            <span className={`rounded-lg px-3 py-1 text-sm font-semibold ${
                                notificacion.tipo === 'compra_urgente'
                                    ? 'bg-red-50 text-red-800'
                                    : notificacion.tipo === 'umbral_minimo'
                                        ? 'bg-amber-50 text-amber-900'
                                        : 'bg-blue-50 text-primary'
                            }`}>
                                {categorias[notificacion.tipo] || notificacion.tipo}
                            </span>

                            <span className="text-sm text-on-surface-variant">
                                {new Date(notificacion.fecha).toLocaleString('es-AR')}
                            </span>
                        </div>

                        <h2 className="mt-3 text-lg font-bold">
                            {notificacion.asunto}
                        </h2>

                        <p className="mt-2 text-on-surface-variant">
                            {notificacion.mensaje}
                        </p>

                        <p className="mt-3 break-all text-sm text-on-surface-variant">
                            Referencia: {notificacion.referencia}
                        </p>

                        <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
                            <span className={`text-sm font-semibold ${
                                notificacion.leida
                                    ? 'text-slate-500'
                                    : 'text-primary'
                            }`}>
                                {notificacion.leida ? 'Leída' : '● No leída'}
                            </span>

                            {!notificacion.leida && (
                                <button
                                    onClick={() => leerNotificacion(notificacion.id)}
                                    disabled={procesando}
                                    className="rounded-lg border border-primary px-4 py-2 font-semibold text-primary hover:bg-blue-50 disabled:opacity-50"
                                >
                                    Marcar como leída
                                </button>
                            )}
                        </div>
                    </article>
                ))}
            </div>
        </main>
    );
}