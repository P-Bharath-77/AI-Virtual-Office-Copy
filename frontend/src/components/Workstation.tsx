import { Html } from '@react-three/drei'
import type { CSSProperties } from 'react'
import type { OfficeEmployee } from '../data/employees'
import { EmployeeAvatar } from './EmployeeAvatar'

interface WorkstationProps {
  employee: OfficeEmployee
  selected: boolean
  onSelect: (employeeId: number) => void
}

export function Workstation({ employee, selected, onSelect }: WorkstationProps) {
  const [x, y, z] = employee.position
  return (
    <group
      position={[x, y, z]}
      onClick={(event) => { event.stopPropagation(); onSelect(employee.id) }}
      onPointerOver={() => { document.body.style.cursor = 'pointer' }}
      onPointerOut={() => { document.body.style.cursor = 'default' }}
    >
      {selected && (
        <mesh position={[0, 0.045, 0]} rotation={[-Math.PI / 2, 0, 0]}>
          <ringGeometry args={[1.32, 1.43, 48]} />
          <meshBasicMaterial color="#56e4e2" transparent opacity={0.86} />
        </mesh>
      )}
      {/* Desk top and understated metal legs */}
      <mesh position={[0, 1.05, 0]} castShadow receiveShadow>
        <boxGeometry args={[2.35, 0.13, 1.05]} />
        <meshStandardMaterial color={selected ? '#31566a' : '#263b4c'} roughness={0.38} metalness={0.25} />
      </mesh>
      {[-0.95, 0.95].map((legX) => [-0.37, 0.37].map((legZ) => (
        <mesh key={`${legX}-${legZ}`} position={[legX, 0.52, legZ]} castShadow>
          <boxGeometry args={[0.075, 1.04, 0.075]} />
          <meshStandardMaterial color="#426073" metalness={0.65} roughness={0.35} />
        </mesh>
      )))}
      {/* Monitor, bezel, stand, keyboard */}
      <mesh position={[0, 1.72, -0.28]} castShadow>
        <boxGeometry args={[0.94, 0.58, 0.075]} />
        <meshStandardMaterial color="#101923" roughness={0.32} />
      </mesh>
      <mesh position={[0, 1.73, -0.235]}>
        <planeGeometry args={[0.82, 0.46]} />
        <meshStandardMaterial color="#18374a" emissive="#087f91" emissiveIntensity={0.26} roughness={0.55} />
      </mesh>
      <mesh position={[0, 1.39, -0.28]}>
        <boxGeometry args={[0.09, 0.23, 0.09]} />
        <meshStandardMaterial color="#6c8392" metalness={0.6} />
      </mesh>
      <mesh position={[0, 1.27, -0.25]}>
        <boxGeometry args={[0.42, 0.045, 0.24]} />
        <meshStandardMaterial color="#536b7b" metalness={0.4} />
      </mesh>
      <mesh position={[0, 1.13, 0.12]}>
        <boxGeometry args={[0.7, 0.045, 0.23]} />
        <meshStandardMaterial color="#152431" roughness={0.7} />
      </mesh>

      {/* Chair and placeholder employee */}
      <mesh position={[0, 0.5, 0.7]} castShadow>
        <boxGeometry args={[0.72, 0.13, 0.7]} />
        <meshStandardMaterial color="#1b2b3b" roughness={0.65} />
      </mesh>
      <mesh position={[0, 0.93, 1.02]} castShadow>
        <boxGeometry args={[0.72, 0.82, 0.13]} />
        <meshStandardMaterial color="#22394b" roughness={0.68} />
      </mesh>
      <mesh position={[0, 0.27, 0.7]}>
        <cylinderGeometry args={[0.08, 0.08, 0.42, 12]} />
        <meshStandardMaterial color="#718999" metalness={0.65} />
      </mesh>
      <mesh position={[0, 0.08, 0.7]}>
        <cylinderGeometry args={[0.37, 0.37, 0.06, 16]} />
        <meshStandardMaterial color="#405a6c" metalness={0.55} />
      </mesh>
      <group rotation={[0, Math.PI, 0]}>
        <EmployeeAvatar employee={employee} />
      </group>
      <Html position={[0, 2.62, 0.62]} center distanceFactor={10} style={{ pointerEvents: 'auto' }}>
        <button
          type="button"
          className={`avatar-label ${selected ? 'avatar-label-selected' : ''}`}
          style={{ '--employee-color': employee.color } as CSSProperties}
          onClick={(event) => { event.stopPropagation(); onSelect(employee.id) }}
          aria-label={`View ${employee.name}, ${employee.role}`}
        >
          <strong>{employee.name}</strong>
          <span>{employee.role}</span>
        </button>
      </Html>
    </group>
  )
}
