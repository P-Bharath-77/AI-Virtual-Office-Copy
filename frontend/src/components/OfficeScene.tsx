import { useEffect, useRef } from 'react'
import { Canvas } from '@react-three/fiber'
import { OrbitControls } from '@react-three/drei'
import type { OrbitControls as OrbitControlsImpl } from 'three-stdlib'
import type { OfficeEmployee } from '../data/employees'
import { Workstation } from './Workstation'

function Room({ employees }: { employees: OfficeEmployee[] }) {
  return (
    <group>
      <mesh position={[0, -0.16, 0]} receiveShadow>
        <boxGeometry args={[13.2, 0.3, 9.6]} />
        <meshStandardMaterial color="#172838" roughness={0.86} />
      </mesh>
      <mesh position={[0, 2.7, -4.82]} receiveShadow>
        <boxGeometry args={[13.2, 5.7, 0.18]} />
        <meshStandardMaterial color="#132535" roughness={0.9} />
      </mesh>
      {/* Open sides keep the full floor plan visible while orbiting. */}
      {/* Cyan architectural accents */}
      <mesh position={[0, 0.02, -4.7]}>
        <boxGeometry args={[12.7, 0.045, 0.04]} />
        <meshBasicMaterial color="#2ab9c8" />
      </mesh>
      <mesh position={[0, 5.55, -4.7]}>
        <boxGeometry args={[12.7, 0.035, 0.04]} />
        <meshBasicMaterial color="#21667a" />
      </mesh>
      <gridHelper args={[12.8, 32, '#285064', '#1c3445']} position={[0, 0.005, 0]} />
      {/* Four separated workstation floor pads */}
      {employees.map((employee) => (
        <mesh key={employee.id} position={[employee.position[0], 0.01, employee.position[2]]}>
          <boxGeometry args={[3.0, 0.025, 2.55]} />
          <meshStandardMaterial color="#1b3041" roughness={0.9} />
        </mesh>
      ))}
      {/* Minimal plants soften the room corners */}
      {[[-5.5, 0, -3.7], [5.5, 0, -3.7], [-5.5, 0, 3.7], [5.5, 0, 3.7]].map((position, index) => (
        <group key={index} position={position as [number, number, number]}>
          <mesh position={[0, 0.24, 0]}>
            <cylinderGeometry args={[0.28, 0.22, 0.48, 14]} />
            <meshStandardMaterial color="#304b58" roughness={0.8} />
          </mesh>
          <mesh position={[0, 0.82, 0]}>
            <sphereGeometry args={[0.4, 12, 10]} />
            <meshStandardMaterial color="#3d806f" roughness={0.92} />
          </mesh>
          <mesh position={[0.18, 1.12, 0.05]}>
            <sphereGeometry args={[0.24, 12, 10]} />
            <meshStandardMaterial color="#4a9376" roughness={0.92} />
          </mesh>
        </group>
      ))}
    </group>
  )
}

interface OfficeSceneProps {
  employees: OfficeEmployee[]
  selectedEmployeeId: number | null
  onSelectEmployee: (employeeId: number | null) => void
  resetToken: number
}

type OfficeContentsProps = OfficeSceneProps

function OfficeContents({ employees, selectedEmployeeId, onSelectEmployee, resetToken }: OfficeContentsProps) {
  const controlsRef = useRef<OrbitControlsImpl>(null)

  useEffect(() => {
    if (resetToken > 0) controlsRef.current?.reset()
  }, [resetToken])

  return (
    <>
      <color attach="background" args={['#0b1724']} />
      <fog attach="fog" args={['#0b1724', 15, 27]} />
      <ambientLight intensity={1.15} color="#bfd7e8" />
      <hemisphereLight intensity={0.55} color="#d7edff" groundColor="#182839" />
      <directionalLight position={[-4, 9, 5]} intensity={2.4} color="#d8efff" castShadow
        shadow-mapSize-width={2048} shadow-mapSize-height={2048} />
      <pointLight position={[0, 4.8, -2.7]} intensity={70} distance={12} color="#42b8ce" />
      <pointLight position={[0, 3.4, 3]} intensity={45} distance={9} color="#657aff" />
      <Room employees={employees} />
      {employees.map((employee) => (
        <Workstation
          key={employee.id}
          employee={employee}
          selected={selectedEmployeeId === employee.id}
          onSelect={onSelectEmployee}
        />
      ))}
      <OrbitControls
        ref={controlsRef}
        makeDefault
        target={[0, 1, 0]}
        enableDamping
        dampingFactor={0.075}
        minDistance={7}
        maxDistance={19}
        minPolarAngle={0.42}
        maxPolarAngle={1.35}
        rotateSpeed={0.62}
        zoomSpeed={0.72}
      />
    </>
  )
}

export function OfficeScene(props: OfficeSceneProps) {
  return (
    <Canvas
      shadows
      dpr={[1, 1.75]}
      camera={{ position: [0, 11.5, 15.5], fov: 42, near: 0.1, far: 60 }}
      gl={{ antialias: true, alpha: false }}
      onPointerMissed={() => props.onSelectEmployee(null)}
    >
      <OfficeContents {...props} />
    </Canvas>
  )
}
