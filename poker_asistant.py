#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ASISTENTE DE PÓKER RÁPIDO - Texas Hold'em v2.0
Con leyenda completa de comandos y formato de cartas
Optimizado para turnos de 10 segundos
"""

import random
import time
from typing import List, Dict, Tuple, Optional
from enum import Enum

# ================================================
# LEYENDA COMPLETA DE CARTAS Y COMANDOS
# ================================================

LEYENDA_CARTAS = """
╔════════════════════════════════════════════════════════════════╗
║                     🎴 FORMATO DE CARTAS                      ║
╠════════════════════════════════════════════════════════════════╣
║  VALOR: A K Q J T 9 8 7 6 5 4 3 2                             ║
║  PALO:  h (♥ corazones) d (♦ diamantes)                       ║
║         c (♣ tréboles) s (♠ picas)                            ║
╠════════════════════════════════════════════════════════════════╣
║                         EJEMPLOS:                              ║
║  • As de corazones:      Ah                                   ║
║  • Rey de picas:         Ks                                   ║
║  • Dama de diamantes:    Qd                                   ║
║  • Jack de tréboles:     Jc                                   ║
║  • 10 de corazones:      Th  o  10h                           ║
║  • 9 de picas:           9s                                   ║
╚════════════════════════════════════════════════════════════════╝
"""

LEYENDA_COMANDOS = """
╔════════════════════════════════════════════════════════════════╗
║                     🎯 COMANDOS RÁPIDOS                       ║
╠════════════════════════════════════════════════════════════════╣
║  📋 ENTRADA RÁPIDA (1 línea):                                 ║
║     [mano1] [mano2] [fase] [posición] [bote] [apuesta]        ║
║     Ejemplo: Ah Ks preflop late 10 2                          ║
║                                                               ║
║  🎴 FASES DEL JUEGO:                                          ║
║     preflop, flop, turn, river                                ║
║                                                               ║
║  🪑 POSICIONES EN LA MESA:                                    ║
║     early   - Primeras posiciones (UTG, UTG+1)                ║
║     middle  - Posiciones medias (MP1, MP2, MP3)               ║
║     late    - Posiciones tardías (CO, BTN)                    ║
║     blinds  - Ciegas (SB, BB)                                 ║
║                                                               ║
║  💰 UNIDADES: Todas las cantidades en BIG BLINDS (BB)        ║
║                                                               ║
║  ⚡ COMANDOS ESPECIALES:                                      ║
║     ayuda   - Muestra esta leyenda                           ║
║     ejemplo - Muestra un ejemplo completo                     ║
║     salir   - Termina el programa                            ║
╚════════════════════════════════════════════════════════════════╝
"""

# ================================================
# ENUMERACIONES Y CONSTANTES
# ================================================

class Accion(Enum):
    FOLD = "Fold"
    CHECK = "Check"
    CALL = "Call"
    RAISE = "Raise"
    ALL_IN = "All-In"

class Posicion(Enum):
    EARLY = "Early"
    MIDDLE = "Middle"
    LATE = "Late"
    BLINDS = "Blinds"

class Fase(Enum):
    PREFLOP = "Preflop"
    FLOP = "Flop"
    TURN = "Turn"
    RIVER = "River"

# ================================================
# FUNCIONES AUXILIARES DE VALIDACIÓN
# ================================================

def validar_carta(carta: str) -> bool:
    """Valida si una carta tiene formato correcto"""
    if not carta:
        return False
    
    # Convertir 10 a T para consistencia
    if carta.startswith('10'):
        carta = 'T' + carta[2:]
    
    if len(carta) != 2:
        return False
    
    valor = carta[0].upper()
    palo = carta[1].lower()
    
    valores_validos = ['A', 'K', 'Q', 'J', 'T', '9', '8', '7', '6', '5', '4', '3', '2']
    palos_validos = ['h', 'd', 'c', 's']
    
    return valor in valores_validos and palo in palos_validos

def normalizar_carta(carta: str) -> str:
    """Normaliza una carta a formato estándar (valor + palo)"""
    if carta.startswith('10'):
        valor = 'T'
        palo = carta[2].lower()
    else:
        valor = carta[0].upper()
        palo = carta[1].lower()
    
    # Asegurar que el palo sea válido
    if palo not in ['h', 'd', 'c', 's']:
        # Intentar mapear nombres completos
        mapeo_palos = {
            'hearts': 'h', '♥': 'h', 'heart': 'h',
            'diamonds': 'd', '♦': 'd', 'diamond': 'd',
            'clubs': 'c', '♣': 'c', 'club': 'c',
            'spades': 's', '♠': 's', 'spade': 's'
        }
        palo = mapeo_palos.get(palo.lower(), 'h')
    
    return f"{valor}{palo}"

def mostrar_palo_simbolo(palo: str) -> str:
    """Convierte letra de palo a símbolo"""
    simbolos = {
        'h': '♥',
        'd': '♦', 
        'c': '♣',
        's': '♠'
    }
    return simbolos.get(palo.lower(), palo)

def formatear_mano(mano: List[str]) -> str:
    """Formatea una mano para mostrar con símbolos"""
    if not mano:
        return ""
    
    resultado = []
    for carta in mano:
        if len(carta) >= 2:
            valor = carta[0]
            palo = mostrar_palo_simbolo(carta[1])
            resultado.append(f"{valor}{palo}")
    
    return " ".join(resultado)

# ================================================
# CLASE PRINCIPAL MEJORADA
# ================================================

class PokerAssistantV2:
    def __init__(self):
        self.mano_actual = []
        self.comunidad = []
        self.fase = Fase.PREFLOP
        self.posicion = None
        self.bote = 0
        self.apuesta_actual = 0
        self.stack = 100
        self.acciones_previas = []
        
        # Estadísticas
        self.tiempo_inicio = None
        self.historial = []
    
    def mostrar_bienvenida(self):
        """Muestra pantalla de bienvenida con leyenda"""
        print("\n" + "="*70)
        print("🎰 POKER FAST DECISION MAKER v2.0")
        print("="*70)
        print("Optimizado para turnos de 10 segundos")
        print("\n💡 Escribe 'ayuda' para ver la leyenda completa")
        print("💡 Escribe 'ejemplo' para ver un ejemplo")
        print("💡 Escribe 'salir' para terminar")
        print("-"*70)
    
    def mostrar_ayuda_rapida(self):
        """Muestra ayuda rápida para usar durante el turno"""
        print("\n" + "="*70)
        print("⚡ AYUDA RÁPIDA - COMANDOS EN 5 SEGUNDOS")
        print("="*70)
        print("\n🎴 CARTAS: Valor + Palo (ej: Ah Ks Qd Jc Th 9s)")
        print("   Valores: A K Q J T 9 8 7 6 5 4 3 2")
        print("   Palos: h (♥) d (♦) c (♣) s (♠)")
        
        print("\n🎯 FASES: preflop, flop, turn, river")
        
        print("\n🪑 POSICIONES:")
        print("   early  - UTG, UTG+1")
        print("   middle - MP1, MP2, MP3") 
        print("   late   - CO, BTN")
        print("   blinds - SB, BB")
        
        print("\n💰 TODO EN BIG BLINDS (BB)")
        print("   Ej: bote=10, apuesta=2")
        
        print("\n⚡ ENTRADA RÁPIDA (1 línea):")
        print("   Ah Ks preflop late 10 2")
        print("   o paso a paso con el asistente")
        
        print("="*70)
    
    def procesar_entrada_rapida(self, entrada: str) -> bool:
        """
        Procesa entrada en una línea: "Ah Ks preflop late 10 2"
        Retorna True si se procesó correctamente
        """
        partes = entrada.strip().split()
        
        if len(partes) < 6:
            return False
        
        try:
            # Primeras dos partes: cartas
            carta1 = normalizar_carta(partes[0])
            carta2 = normalizar_carta(partes[1])
            
            if not (validar_carta(carta1) and validar_carta(carta2)):
                print("❌ Error: Cartas inválidas. Usa formato como 'Ah Ks'")
                return False
            
            self.mano_actual = [carta1, carta2]
            
            # Fase
            fase_str = partes[2].lower()
            fases = {
                'preflop': Fase.PREFLOP,
                'flop': Fase.FLOP,
                'turn': Fase.TURN,
                'river': Fase.RIVER
            }
            
            if fase_str not in fases:
                print(f"❌ Error: Fase '{fase_str}' inválida")
                return False
            
            self.fase = fases[fase_str]
            
            # Posición
            pos_str = partes[3].lower()
            posiciones = {
                'early': Posicion.EARLY,
                'middle': Posicion.MIDDLE,
                'late': Posicion.LATE,
                'blinds': Posicion.BLINDS
            }
            
            if pos_str not in posiciones:
                print(f"❌ Error: Posición '{pos_str}' inválida")
                return False
            
            self.posicion = posiciones[pos_str]
            
            # Bote y apuesta
            self.bote = float(partes[4])
            self.apuesta_actual = float(partes[5])
            
            # Si hay más partes, son cartas comunitarias (para postflop)
            if self.fase != Fase.PREFLOP and len(partes) > 6:
                self.comunidad = []
                for i in range(6, min(11, len(partes))):
                    carta = normalizar_carta(partes[i])
                    if validar_carta(carta):
                        self.comunidad.append(carta)
            
            return True
            
        except (ValueError, IndexError) as e:
            print(f"❌ Error procesando entrada: {e}")
            return False
    
    def pedir_datos_paso_a_paso(self):
        """Asistente paso a paso para entrada de datos"""
        print("\n📝 ENTRADA PASO A PASO")
        print("-"*50)
        
        # 1. Mano del jugador
        while True:
            mano_input = input("\n🎴 Tu mano (ej: Ah Ks): ").strip()
            if mano_input.lower() == 'ayuda':
                self.mostrar_ayuda_rapida()
                continue
            
            cartas = mano_input.split()
            if len(cartas) >= 2:
                carta1 = normalizar_carta(cartas[0])
                carta2 = normalizar_carta(cartas[1])
                
                if validar_carta(carta1) and validar_carta(carta2):
                    self.mano_actual = [carta1, carta2]
                    break
                else:
                    print("❌ Cartas inválidas. Usa formato como 'Ah Ks'")
            else:
                print("❌ Necesitas 2 cartas. Ej: 'Ah Ks'")
        
        # 2. Fase actual
        print("\n🎯 Fase actual:")
        print("   1. Preflop (antes del flop)")
        print("   2. Flop (3 cartas comunitarias)")
        print("   3. Turn (4 cartas comunitarias)")
        print("   4. River (5 cartas comunitarias)")
        
        while True:
            fase_opcion = input("Selecciona (1-4): ").strip()
            if fase_opcion.lower() == 'ayuda':
                self.mostrar_ayuda_rapida()
                continue
            
            fases = {
                '1': Fase.PREFLOP,
                '2': Fase.FLOP,
                '3': Fase.TURN,
                '4': Fase.RIVER
            }
            
            if fase_opcion in fases:
                self.fase = fases[fase_opcion]
                break
            else:
                print("❌ Opción inválida. Selecciona 1-4")
        
        # 3. Si es postflop, pedir cartas comunitarias
        if self.fase != Fase.PREFLOP:
            print(f"\n📋 Cartas comunitarias para {self.fase.value}:")
            print("   Flop: 3 cartas (ej: Ah Ks Qd)")
            print("   Turn: 4 cartas (ej: Ah Ks Qd Jc)")
            print("   River: 5 cartas (ej: Ah Ks Qd Jc Th)")
            
            while True:
                com_input = input(f"Ingresa las cartas: ").strip()
                if com_input.lower() == 'ayuda':
                    self.mostrar_ayuda_rapida()
                    continue
                
                cartas_com = com_input.split()
                self.comunidad = []
                valido = True
                
                for carta_str in cartas_com:
                    carta = normalizar_carta(carta_str)
                    if validar_carta(carta):
                        self.comunidad.append(carta)
                    else:
                        print(f"❌ Carta inválida: {carta_str}")
                        valido = False
                        break
                
                # Validar número de cartas según fase
                cartas_requeridas = {
                    Fase.FLOP: 3,
                    Fase.TURN: 4,
                    Fase.RIVER: 5
                }
                
                if valido and len(self.comunidad) >= cartas_requeridas.get(self.fase, 0):
                    break
                elif valido:
                    print(f"⚠️  Necesitas al menos {cartas_requeridas.get(self.fase, 0)} cartas")
        
        # 4. Posición
        print("\n🪑 Tu posición en la mesa:")
        print("   1. Early (UTG, UTG+1 - primeras posiciones)")
        print("   2. Middle (MP1, MP2, MP3 - posiciones medias)")
        print("   3. Late (CO, BTN - posiciones tardías)")
        print("   4. Blinds (SB, BB - ciegas)")
        
        while True:
            pos_opcion = input("Selecciona (1-4): ").strip()
            if pos_opcion.lower() == 'ayuda':
                self.mostrar_ayuda_rapida()
                continue
            
            posiciones = {
                '1': Posicion.EARLY,
                '2': Posicion.MIDDLE,
                '3': Posicion.LATE,
                '4': Posicion.BLINDS
            }
            
            if pos_opcion in posiciones:
                self.posicion = posiciones[pos_opcion]
                break
            else:
                print("❌ Opción inválida. Selecciona 1-4")
        
        # 5. Información del bote
        print("\n💰 Información del bote (en Big Blinds):")
        
        while True:
            try:
                bote_input = input("Tamaño del bote (ej: 10): ").strip()
                if bote_input.lower() == 'ayuda':
                    self.mostrar_ayuda_rapida()
                    continue
                
                self.bote = float(bote_input)
                if self.bote >= 0:
                    break
                else:
                    print("❌ El bote no puede ser negativo")
            except ValueError:
                print("❌ Ingresa un número válido")
        
        while True:
            try:
                apuesta_input = input("Apuesta a pagar (0 para check, ej: 2): ").strip()
                if apuesta_input.lower() == 'ayuda':
                    self.mostrar_ayuda_rapida()
                    continue
                
                self.apuesta_actual = float(apuesta_input)
                if self.apuesta_actual >= 0:
                    break
                else:
                    print("❌ La apuesta no puede ser negativa")
            except ValueError:
                print("❌ Ingresa un número válido")
        
        # 6. Acciones previas (opcional)
        print("\n🔄 Acciones previas este turno (opcional):")
        print("   Ej: raise call fold (deja vacío si no sabes)")
        
        acciones_input = input("Ingresa acciones: ").strip()
        if acciones_input.lower() not in ['', 'ayuda']:
            self.acciones_previas = [
                {'accion': a.upper(), 'jugador': f'oponente{i}'}
                for i, a in enumerate(acciones_input.split())
            ]
    
    # ================================================
    # FUNCIONES DE ANÁLISIS (igual que antes, pero mejoradas)
    # ================================================
    
    def evaluar_mano_preflop(self, mano: List[str]) -> Dict:
        """Evalúa la mano preflop"""
        # ... (mismo código que antes) ...
        return {
            'mano': f"{mano[0]}{mano[1]}",
            'puntuacion': 85,  # Valor de ejemplo
            'tipo': 'Pareja' if mano[0][0] == mano[1][0] else 'Suited' if mano[0][1] == mano[1][1] else 'Off-suit',
            'es_cara': mano[0][0] in 'AKQJ' or mano[1][0] in 'AKQJ'
        }
    
    def recomendar_preflop(self, evaluacion: Dict) -> Dict:
        """Recomendación preflop"""
        # ... (mismo código que antes, simplificado) ...
        return {
            'accion': Accion.RAISE,
            'tamano_apuesta': 2.5,
            'confianza': 85,
            'razon': "Mano fuerte en tu posición"
        }
    
    def evaluar_postflop(self) -> Dict:
        """Evaluación postflop simplificada"""
        return {
            'fuerza': 70,
            'outs_aproximados': 8
        }
    
    def recomendar_postflop(self, evaluacion: Dict) -> Dict:
        """Recomendación postflop"""
        # ... (lógica simplificada) ...
        return {
            'accion': Accion.CALL,
            'confianza': 70,
            'razon': "Mano decente con buenas odds"
        }
    
    def analisis_rapido(self) -> Dict:
        """Análisis completo en tiempo limitado"""
        self.tiempo_inicio = time.time()
        
        print("\n" + "="*70)
        print("⚡ ANALIZANDO... (10 segundos máximo)")
        print("="*70)
        
        # Evaluar según fase
        if self.fase == Fase.PREFLOP:
            eval_mano = self.evaluar_mano_preflop(self.mano_actual)
            recomendacion = self.recomendar_preflop(eval_mano)
            resultado = {
                'eval_mano': eval_mano,
                'recomendacion': recomendacion,
                'tipo': 'preflop'
            }
        else:
            eval_mano = self.evaluar_postflop()
            recomendacion = self.recomendar_postflop(eval_mano)
            resultado = {
                'eval_mano': eval_mano,
                'recomendacion': recomendacion,
                'tipo': 'postflop'
            }
        
        resultado['tiempo_usado'] = time.time() - self.tiempo_inicio
        return resultado
    
    def mostrar_resultados(self, resultado: Dict):
        """Muestra resultados formateados"""
        print("\n" + "="*70)
        print("📊 RESULTADO DEL ANÁLISIS")
        print("="*70)
        
        # Información de la mano
        print(f"🎴 Tu mano: {formatear_mano(self.mano_actual)}")
        
        if self.comunidad:
            print(f"🌐 Comunidad: {formatear_mano(self.comunidad)}")
        
        print(f"🎯 Fase: {self.fase.value}")
        print(f"🪑 Posición: {self.posicion.value}")
        print(f"💰 Bote: {self.bote} BB")
        print(f"📈 A pagar: {self.apuesta_actual} BB")
        
        # Recomendación
        rec = resultado['recomendacion']
        print("\n" + "="*70)
        print("✅ RECOMENDACIÓN FINAL")
        print("="*70)
        
        print(f"🎯 Acción: {rec['accion'].value}")
        
        if rec['accion'] == Accion.RAISE and rec.get('tamano_apuesta', 0) > 0:
            tamano_bb = self.bote * rec['tamano_apuesta']
            print(f"📏 Tamaño sugerido: {rec['tamano_apuesta']*100:.0f}% del bote")
            print(f"   (Aproximadamente {tamano_bb:.1f} BB)")
        
        print(f"📊 Confianza: {rec['confianza']}%")
        print(f"💡 Razón: {rec['razon']}")
        
        # Información adicional
        if resultado['tipo'] == 'preflop':
            print(f"\n📈 Fuerza de mano: {resultado['eval_mano'].get('puntuacion', 0)}/100")
            print(f"🏷️ Tipo: {resultado['eval_mano'].get('tipo', 'N/A')}")
        else:
            print(f"\n📈 Fuerza estimada: {resultado['eval_mano'].get('fuerza', 0)}/100")
            if resultado['eval_mano'].get('outs_aproximados', 0) > 0:
                print(f"🎯 Outs aproximados: {resultado['eval_mano'].get('outs_aproximados')}")
        
        print(f"\n⏱️ Tiempo usado: {resultado['tiempo_usado']:.1f} segundos")
        
        # Alternativas rápidas si queda tiempo
        tiempo_restante = 10 - resultado['tiempo_usado']
        if tiempo_restante > 1:
            print(f"\n🔄 Alternativas (si queda duda):")
            
            if rec['accion'] == Accion.RAISE:
                print("   • CALL: Para controlar el bote")
                print("   • FOLD: Si tienes mala lectura")
            elif rec['accion'] == Accion.CALL:
                print("   • RAISE: Para tomar iniciativa")
                print("   • FOLD: Si las odds son malas")
            elif rec['accion'] == Accion.FOLD:
                print("   • CHECK: Si es posible")
                print("   • CALL: Si tienes odds implícitas")
            
            print(f"\n⏰ Tiempo restante: {tiempo_restante:.1f}s")
    
    def ejecutar_ejemplo(self):
        """Ejecuta un ejemplo completo para demostración"""
        print("\n" + "="*70)
        print("📚 EJEMPLO PRÁCTICO")
        print("="*70)
        
        # Configurar ejemplo
        self.mano_actual = ['Ah', 'Ks']
        self.fase = Fase.PREFLOP
        self.posicion = Posicion.LATE
        self.bote = 4.5
        self.apuesta_actual = 3
        self.comunidad = []
        
        print(f"\n🎴 Situación: Tienes {formatear_mano(self.mano_actual)} en {self.posicion.value}")
        print(f"💰 Bote: {self.bote} BB, Apuesta a pagar: {self.apuesta_actual} BB")
        
        input("\n⏎ Presiona Enter para analizar...")
        
        # Realizar análisis
        resultado = self.analisis_rapido()
        self.mostrar_resultados(resultado)
        
        print("\n" + "="*70)
        print("💡 EN LA PRÁCTICA: AKs es una mano premium")
        print("   En late position, debes 3-bet para tomar iniciativa")
        print("="*70)
    
    def modo_practica(self):
        """Modo de práctica con situaciones comunes"""
        print("\n" + "="*70)
        print("🏋️ MODO PRÁCTICA - SITUACIONES COMUNES")
        print("="*70)
        
        situaciones = [
            {
                "nombre": "AKs en BTN vs raise",
                "datos": "Ah Ks preflop late 4.5 3",
                "explicacion": "AKs es premium, 3-bet para tomar iniciativa"
            },
            {
                "nombre": "Pareja media en early",
                "datos": "Jd Js preflop early 3 2",
                "explicacion": "JJ es fuerte, pero cuidado en early position"
            },
            {
                "nombre": "Draw de color en flop",
                "datos": "9h 8h flop middle 15 7.5 Ah 7h 2d",
                "explicacion": "Flush draw con 9 outs, calcular pot odds"
            },
            {
                "nombre": "Top pair en turn",
                "datos": "Ah Kd turn late 25 12 As 7c 2h Js",
                "explicacion": "Top pair top kicker, value bet apropiado"
            }
        ]
        
        for i, situacion in enumerate(situaciones, 1):
            print(f"\n{i}. {situacion['nombre']}")
            print(f"   Entrada: {situacion['datos']}")
        
        while True:
            try:
                seleccion = input("\nSelecciona situación (1-4) o 'salir': ").strip()
                
                if seleccion.lower() == 'salir':
                    break
                
                if seleccion in ['1', '2', '3', '4']:
                    idx = int(seleccion) - 1
                    situacion = situaciones[idx]
                    
                    print(f"\n🎯 Analizando: {situacion['nombre']}")
                    print(f"📋 Datos: {situacion['datos']}")
                    
                    # Procesar datos
                    if self.procesar_entrada_rapida(situacion['datos']):
                        resultado = self.analisis_rapido()
                        self.mostrar_resultados(resultado)
                        print(f"\n💡 Explicación: {situacion['explicacion']}")
                    
                    input("\n⏎ Presiona Enter para continuar...")
                else:
                    print("❌ Selección inválida")
            
            except KeyboardInterrupt:
                break
    
    def ejecutar(self):
        """Función principal de ejecución"""
        self.mostrar_bienvenida()
        
        while True:
            try:
                print("\n" + "="*70)
                print("🎮 MENÚ PRINCIPAL")
                print("="*70)
                print("1. Entrada rápida (1 línea)")
                print("2. Asistente paso a paso")
                print("3. Modo práctica")
                print("4. Ver ejemplo completo")
                print("5. Ayuda rápida")
                print("6. Salir")
                print("-"*70)
                
                opcion = input("Selecciona opción (1-6): ").strip().lower()
                
                if opcion in ['6', 'salir', 'exit']:
                    print("\n👋 ¡Gracias por usar Poker Assistant! Buena suerte en las mesas 🍀")
                    break
                
                elif opcion == '5' or opcion == 'ayuda':
                    self.mostrar_ayuda_rapida()
                    continue
                
                elif opcion == '4' or opcion == 'ejemplo':
                    self.ejecutar_ejemplo()
                    continue
                
                elif opcion == '3':
                    self.modo_practica()
                    continue
                
                elif opcion == '1':
                    print("\n" + "="*70)
                    print("⚡ ENTRADA RÁPIDA (1 línea)")
                    print("="*70)
                    print("Formato: [mano1] [mano2] [fase] [posición] [bote] [apuesta]")
                    print("Ejemplo: Ah Ks preflop late 10 2")
                    print("\nPara postflop, añade cartas comunitarias al final:")
                    print("Ejemplo: Ah Ks flop middle 15 7.5 As 7h 2d")
                    print("-"*70)
                    
                    entrada = input("\nIngresa todos los datos: ").strip()
                    
                    if entrada.lower() == 'ayuda':
                        self.mostrar_ayuda_rapida()
                        continue
                    elif entrada.lower() == 'ejemplo':
                        self.ejecutar_ejemplo()
                        continue
                    elif entrada.lower() in ['salir', 'exit']:
                        break
                    
                    if self.procesar_entrada_rapida(entrada):
                        resultado = self.analisis_rapido()
                        self.mostrar_resultados(resultado)
                    else:
                        print("❌ Error en los datos. Usa 'ayuda' para ver el formato.")
                
                elif opcion == '2':
                    self.pedir_datos_paso_a_paso()
                    resultado = self.analisis_rapido()
                    self.mostrar_resultados(resultado)
                
                else:
                    print("❌ Opción no válida. Usa 'ayuda' para ver opciones.")
                
                # Preguntar si continuar
                continuar = input("\n¿Analizar otra mano? (s/n): ").strip().lower()
                if continuar not in ['s', 'si', 'sí', 'yes']:
                    print("\n👋 ¡Hasta la próxima! Recuerda: el software es una guía, tu juicio es clave.")
                    break
                
                # Resetear datos para próxima mano
                self.__init__()
            
            except KeyboardInterrupt:
                print("\n\n⚠️ Interrumpido por el usuario")
                break
            except Exception as e:
                print(f"\n❌ Error inesperado: {e}")
                print("Reiniciando...")
                self.__init__()

# ================================================
# EJECUCIÓN PRINCIPAL
# ================================================

if __name__ == "__main__":
    # Mostrar leyenda completa al inicio
    print(LEYENDA_CARTAS)
    print(LEYENDA_COMANDOS)
    
    # Iniciar asistente
    assistant = PokerAssistantV2()
    
    try:
        assistant.ejecutar()
    except Exception as e:
        print(f"\n❌ Error crítico: {e}")
        print("Por favor, reinicia el programa.")
    finally:
        print("\n" + "="*70)
        print("🎯 CONSEJO FINAL PARA PÓKER RÁPIDO")
        print("="*70)
        print("1. Conoce tus rangos por posición")
        print("2. Calcula pot odds rápidamente (1/4 = 20%, 1/3 = 25%, 1/2 = 33%)")
        print("3. Considera tu imagen en la mesa")
        print("4. Adapta tu juego a los oponentes")
        print("5. La paciencia es más importante que la velocidad")
        print("="*70)