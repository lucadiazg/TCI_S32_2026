import { obtenerToken } from './authApi';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8001';


// Estructura de una notificación recibida del backend.
export interface Notificacion {
    id: number;
    usuario_id: number;
    tipo: string;
    asunto: string;
    mensaje: string;
    referencia: string;
    fecha: string;
    leida: boolean;
}


// Consultar las notificaciones del usuario autenticado.
export async function obtenerNotificaciones(): Promise<Notificacion[]> {
    const respuesta = await fetch(`${API_URL}/notificaciones/`, {
        headers: {
            Authorization: `Bearer ${obtenerToken()}`,
        },
    });

    if (!respuesta.ok) {
        throw new Error('No se pudieron obtener las notificaciones');
    }

    return respuesta.json();
}


// Marcar una notificación como leída.
export async function marcarNotificacionLeida(
    id: number
): Promise<Notificacion> {
    const respuesta = await fetch(
        `${API_URL}/notificaciones/${id}/leer`,
        {
            method: 'PATCH',
            headers: {
                Authorization: `Bearer ${obtenerToken()}`,
            },
        }
    );

    if (!respuesta.ok) {
        throw new Error('No se pudo marcar la notificación como leída');
    }

    return respuesta.json();
}


// Marcar todas las notificaciones como leídas.
export async function marcarTodasLeidas(): Promise<{ cantidad: number }> {
    const respuesta = await fetch(
        `${API_URL}/notificaciones/leer-todas`,
        {
            method: 'PATCH',
            headers: {
                Authorization: `Bearer ${obtenerToken()}`,
            },
        }
    );

    if (!respuesta.ok) {
        throw new Error('No se pudieron marcar las notificaciones como leídas');
    }

    return respuesta.json();
}