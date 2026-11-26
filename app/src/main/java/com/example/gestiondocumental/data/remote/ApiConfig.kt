package com.example.gestiondocumental.data.remote

import com.example.limpio_moviles.BuildConfig

/**
 * Configuracion de la API REST simulada del modulo de gestion documental.
 *
 * La URL se genera en BuildConfig desde `api.base.url` de local.properties;
 * si no se define, se usa `http://10.0.2.2:8000/`. Así la misma fuente sirve
 * para el emulador y para un dispositivo fisico sin editar codigo.
 *
 * - Emulador Android: `10.0.2.2` es el PC anfitrion visto desde el emulador.
 * - Dispositivo fisico por Wi-Fi: definir `api.base.url=http://192.168.1.10:8000/`
 *   en local.properties y agregar esa IP a
 *   `res/xml/network_security_config.xml` para permitir cleartext.
 * - Dispositivo fisico por USB: ejecutar `adb reverse tcp:8000 tcp:8000` y
 *   definir `api.base.url=http://127.0.0.1:8000/` en local.properties.
 */
object ApiConfig {
    /** URL base configurada en local.properties (por defecto la del emulador). */
    const val BASE_URL: String = BuildConfig.API_BASE_URL
    const val ENDPOINT_DOCUMENTOS: String = "documentos"
}
