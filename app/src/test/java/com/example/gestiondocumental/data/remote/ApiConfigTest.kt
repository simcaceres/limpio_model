package com.example.gestiondocumental.data.remote

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Pruebas de regresion de [ApiConfig].
 *
 * La URL base puede configurarse en local.properties, por eso se validan las
 * invariantes que Retrofit y la guia Semana 15 exigen, no una IP concreta.
 */
class ApiConfigTest {

    @Test
    fun baseUrlTerminaEnBarraPorqueRetrofitLaExige() {
        // Arrange
        val baseUrl = ApiConfig.BASE_URL

        // Act
        val terminaEnBarra = baseUrl.endsWith("/")

        // Assert
        assertTrue("La BASE_URL de Retrofit debe terminar en '/', fue: $baseUrl", terminaEnBarra)
    }

    @Test
    fun baseUrlNoUsaLoopbackDelEquipo() {
        // Arrange
        val baseUrl = ApiConfig.BASE_URL

        // Act
        val contieneLoopback = baseUrl.contains("127.0.0.1")
        val contieneLocalhost = baseUrl.contains("localhost")

        // Assert
        assertFalse(
            "El loopback del telefono no es el PC anfitrion. Fue: $baseUrl",
            contieneLoopback
        )
        assertFalse("La BASE_URL no debe usar 'localhost'. Fue: $baseUrl", contieneLocalhost)
    }

    @Test
    fun endpointDeDocumentosEsElEsperado() {
        // Arrange
        val esperado = "documentos"

        // Act
        val endpoint = ApiConfig.ENDPOINT_DOCUMENTOS

        // Assert
        assertEquals(esperado, endpoint)
    }

    @Test
    fun urlDocumentosTerminaEnLaRutaDeDocumentos() {
        // Arrange
        val baseUrl = ApiConfig.BASE_URL

        // Act
        val urlDocumentos = baseUrl + ApiConfig.ENDPOINT_DOCUMENTOS

        // Assert
        assertTrue(
            "La URL completa debe terminar en /documentos, fue: $urlDocumentos",
            urlDocumentos.endsWith("/documentos")
        )
    }
}
